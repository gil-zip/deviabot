"""HTML, JSON, and CSV report generation for RAG evaluation runs."""

import csv
import html
import json
from pathlib import Path
from typing import Any

from deviabot.core.exceptions import EvaluationError
from deviabot.evaluation.metrics import METRIC_NAMES
from deviabot.evaluation.runner import STRATEGIES


def write_evaluation_reports(run: dict[str, Any], reports_directory: Path | str) -> Path:
    """Write a unique run directory with report.html, results.json/CSV, metadata.json."""
    root = Path(reports_directory)
    output = root / run["run_id"]
    try:
        output.mkdir(parents=True, exist_ok=False)
        payload = {
            "run_id": run["run_id"],
            "status": run["status"],
            "results": run["results"],
            "aggregates": run["aggregates"],
            "negative_results": run["negative_results"],
        }
        (output / "results.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False),
            encoding="utf-8",
        )
        (output / "metadata.json").write_text(
            json.dumps(run["metadata"], ensure_ascii=False, indent=2, allow_nan=False),
            encoding="utf-8",
        )
        _write_csv(run, output / "results.csv")
        (output / "report.html").write_text(_render_html(run), encoding="utf-8")
    except FileExistsError as exc:
        raise EvaluationError(f"Diretório desta execução já existe: {output}") from exc
    except (OSError, TypeError, ValueError) as exc:
        raise EvaluationError(f"Não foi possível gravar os relatórios: {exc}") from exc
    return output


def _write_csv(run: dict[str, Any], path: Path) -> None:
    fields = [
        "record_type",
        "case_id",
        "category",
        "question",
        "strategy",
        "status",
        *METRIC_NAMES,
        "retrieval_latency_ms",
        "generation_latency_ms",
        "evaluation_latency_ms",
        "response",
        "retrieved_contexts",
        "sources",
        "rankings",
        "bm25_rankings",
        "vector_rankings",
        "hybrid_rankings",
        "metric_errors",
        "error_type",
        "error",
        "abstained",
        "human_review",
    ]
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in run["results"]:
            _write_result_row(writer, "main", row)
        for row in run["negative_results"]:
            _write_result_row(writer, "negative", row)


def _write_result_row(writer, record_type: str, row: dict[str, Any]) -> None:
    output = {key: row.get(key) for key in writer.fieldnames}
    output["record_type"] = record_type
    for name in METRIC_NAMES:
        output[name] = row.get("scores", {}).get(name)
    for field in (
        "retrieved_contexts",
        "sources",
        "rankings",
        "bm25_rankings",
        "vector_rankings",
        "hybrid_rankings",
        "metric_errors",
    ):
        output[field] = json.dumps(row.get(field), ensure_ascii=False)
    writer.writerow(output)


def _render_html(run: dict[str, Any]) -> str:
    def esc(value: Any) -> str:
        return html.escape(str(value if value is not None else "—"))

    strategy_names = {"bm25": "BM25", "vector": "Vector Search", "hybrid": "Hybrid Search (RRF)"}
    aggregate_rows = []
    chart_rows = []
    for strategy in STRATEGIES:
        aggregate = run["aggregates"][strategy]
        metric_cells = []
        for metric in METRIC_NAMES:
            value = aggregate["metrics"][metric]["mean"]
            label = f"{value:.3f}" if value is not None else "—"
            width = max(0, min(100, round(value * 100))) if value is not None else 0
            metric_cells.append(f"<td><strong>{label}</strong><div class='bar'><span style='width:{width}%'></span></div></td>")
        aggregate_rows.append(
            "<tr><th>" + esc(strategy_names[strategy]) + "</th>"
            + "".join(metric_cells)
            + f"<td>{aggregate['completed_count']}</td><td>{aggregate['partial_count']}</td><td>{aggregate['failed_count']}</td>"
            + f"<td>{esc(aggregate['mean_retrieval_latency_ms'])}</td><td>{esc(aggregate['mean_generation_latency_ms'])}</td></tr>"
        )
        chart_rows.append("<p>" + esc(strategy_names[strategy]) + ": " + ", ".join(
            f"{esc(name)}={esc(aggregate['metrics'][name]['mean'])}" for name in METRIC_NAMES
        ) + "</p>")

    result_rows = []
    ranking_inspections = []
    for row in run["results"]:
        scores = " ".join(
            f"<li>{esc(name)}: {esc(row['scores'].get(name))}</li>" for name in METRIC_NAMES
        )
        sources = "<br>".join(
            f"{esc(source.get('filename'))} p.{esc(source.get('page_start'))}–{esc(source.get('page_end'))} [{esc(source.get('chunk_id'))}]"
            for source in row.get("sources", [])
        ) or "—"
        result_rows.append(
            "<tr>"
            + f"<td>{esc(row['case_id'])}</td><td>{esc(row['category'])}</td><td>{esc(row['strategy'])}</td>"
            + f"<td>{esc(row['status'])}</td><td>{esc(row['question'])}</td><td>{esc(row['response'])}</td>"
            + f"<td><ul>{scores}</ul></td><td>{sources}</td>"
            + f"<td>{esc(row['retrieval_latency_ms'])}</td><td>{esc(row['generation_latency_ms'])}</td><td>{esc(row['evaluation_latency_ms'])}</td>"
            + f"<td>{esc(row['error'] or row['metric_errors'] or '—')}</td></tr>"
        )
        ranking_inspections.append(
            "<details><summary>"
            + f"{esc(row['case_id'])} · {esc(row['category'])} · {esc(row['strategy'])}"
            + "</summary>"
            + _render_ranking_table("Candidatos BM25", row.get("bm25_rankings", []), esc)
            + _render_ranking_table("Candidatos vetoriais", row.get("vector_rankings", []), esc)
            + _render_ranking_table("Ranking final RRF", row.get("hybrid_rankings", []), esc)
            + "</details>"
        )

    negative_rows = []
    for row in run["negative_results"]:
        negative_rows.append(
            "<tr>"
            + f"<td>{esc(row['case_id'])}</td><td>{esc(row['question'])}</td><td>{esc(row['status'])}</td>"
            + f"<td>{esc(row['abstained'])}</td><td>{esc(row['response'])}</td><td>{esc(row['human_review'])}</td>"
            + f"<td>{esc(row['error'])}</td></tr>"
        )

    category_rows = []
    for category, strategy_aggregates in run["aggregates"].get("by_category", {}).items():
        for strategy in STRATEGIES:
            metrics = strategy_aggregates[strategy]["metrics"]
            category_rows.append(
                "<tr>"
                + f"<td>{esc(category)}</td><td>{esc(strategy_names[strategy])}</td>"
                + "".join(f"<td>{esc(metrics[name]['mean'])}</td>" for name in METRIC_NAMES)
                + "</tr>"
            )

    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>Relatório RAG {esc(run['run_id'])}</title>
<style>body{{font:15px/1.5 system-ui,sans-serif;margin:2rem;color:#17202a}}table{{border-collapse:collapse;width:100%;margin:1rem 0}}th,td{{border:1px solid #ccd1d1;padding:.5rem;text-align:left;vertical-align:top}}th{{background:#f2f4f4}}.bar{{height:6px;background:#e5e7e9;margin-top:4px}}.bar span{{display:block;height:100%;background:#2874a6}}.scroll{{overflow:auto}}ul{{margin:0;padding-left:1.2rem}}</style></head>
<body><h1>Avaliação formal do RAG</h1><p>Execução: <code>{esc(run['run_id'])}</code> — estado: <strong>{esc(run['status'])}</strong></p>
<h2>Resumo executivo e configuração</h2><p>Casos principais: {esc(run['metadata']['main_case_count'])}; casos negativos: {esc(run['metadata']['negative_case_count'])}. Corpus: <code>{esc(run['metadata']['corpus_fingerprint'])}</code>.</p>
<p>Gerador: {esc(run['metadata']['generator']['model'])}; avaliador: {esc(run['metadata']['evaluator']['model'])}; RAGAS: {esc(run['metadata']['evaluator']['ragas_version'])}.</p>
<h2>Resultados agregados por estratégia</h2><div class="scroll"><table><thead><tr><th>Estratégia</th>{''.join(f'<th>{esc(name)}</th>' for name in METRIC_NAMES)}<th>Concluídos</th><th>Parciais</th><th>Falhas</th><th>Recuperação média (ms)</th><th>Geração média (ms)</th></tr></thead><tbody>{''.join(aggregate_rows)}</tbody></table></div>
<h2>Resultados individuais e evidências</h2><div class="scroll"><table><thead><tr><th>ID</th><th>Categoria</th><th>Estratégia</th><th>Estado</th><th>Pergunta</th><th>Resposta</th><th>Métricas</th><th>Fontes recuperadas</th><th>Recuperação (ms)</th><th>Geração (ms)</th><th>Avaliação (ms)</th><th>Falhas</th></tr></thead><tbody>{''.join(result_rows)}</tbody></table></div>
<h2>Inspeção dos rankings por caso</h2><p>Expanda um caso para ver os candidatos originais, a fusão RRF e quais chunks foram enviados no contexto.</p>{''.join(ranking_inspections)}
<h2>Resultados agregados por categoria</h2><div class="scroll"><table><thead><tr><th>Categoria</th><th>Estratégia</th>{''.join(f'<th>{esc(name)} média</th>' for name in METRIC_NAMES)}</tr></thead><tbody>{''.join(category_rows)}</tbody></table></div>
<h2>Casos negativos (revisão humana pendente)</h2><div class="scroll"><table><thead><tr><th>ID</th><th>Pergunta</th><th>Estado</th><th>Abstenção</th><th>Resposta</th><th>Revisão humana</th><th>Falha</th></tr></thead><tbody>{''.join(negative_rows)}</tbody></table></div>
<h2>Diagnóstico</h2><p>Pontuações e falhas são evidências exploratórias; diferenças e causas devem ser revisadas considerando os contextos e as respostas individuais. Casos negativos aguardam inspeção humana.</p>
</body></html>"""


def _render_ranking_table(title: str, rankings: list[dict[str, Any]], esc) -> str:
    if not rankings:
        return f"<h4>{esc(title)}</h4><p>Não aplicável ou sem candidatos.</p>"
    rows = []
    for item in rankings:
        rank = item.get("final_rank", item.get("rank"))
        page_start = item.get("page_start")
        page_end = item.get("page_end")
        page = page_start if page_end in (None, page_start) else f"{page_start}-{page_end}"
        used = "Sim" if item.get("used_in_context") else "Não"
        rows.append(
            "<tr>"
            + f"<td>{esc(rank)}</td><td>{esc(item.get('chunk_id'))}</td>"
            + f"<td>{esc(item.get('document') or item.get('filename'))}</td>"
            + f"<td>{esc(page)}</td><td>{esc(item.get('score'))}</td>"
            + f"<td>{esc(item.get('bm25_rank'))}</td><td>{esc(item.get('vector_rank'))}</td>"
            + f"<td>{esc(item.get('rrf_score'))}</td><td>{used}</td></tr>"
        )
    return (
        f"<h4>{esc(title)}</h4><div class='scroll'><table><thead><tr>"
        "<th>Posição</th><th>Chunk</th><th>Documento</th><th>Página(s)</th>"
        "<th>Score</th><th>Rank BM25</th><th>Rank vetorial</th><th>Score RRF</th>"
        f"<th>No contexto</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
    )
