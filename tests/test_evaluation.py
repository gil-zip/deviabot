"""Offline tests for dataset validation, RAGAS scoring, experiment runs, and reports."""

import asyncio
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace

import pymupdf
import pytest

from deviabot.core.config import load_settings
from deviabot.core.exceptions import EvaluationError, ProviderError
from deviabot.core.models import DocumentChunk
from deviabot.evaluation.dataset import (
    EvaluationDataset,
    load_evaluation_dataset,
    validate_source_documents,
)
from deviabot.evaluation.metrics import METRIC_NAMES, MetricBatchResult, RagasMetricEvaluator
from deviabot.evaluation.reports import write_evaluation_reports
from deviabot.evaluation.runner import (
    STRATEGIES,
    run_evaluation,
    validate_index_alignment,
)
from deviabot.generation.rag_pipeline import RAGResult

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "data" / "evaluation" / "evaluation_dataset.schema.json"
CATEGORIES = (
    "conceitos_fundamentais",
    "desenvolvimento_assistido_ia",
    "harness_agentes",
    "arquitetura_rag",
    "perguntas_integradas",
)


def _dataset_data(main_count: int = 20, negative_count: int = 5) -> dict:
    return {
        "schema_version": "1.0",
        "main_cases": [
            {
                "id": f"EV-{idx:03d}",
                "category": CATEGORIES[idx % len(CATEGORIES)],
                "question": f"Pergunta real de avaliação número {idx:03d}?",
                "reference": f"Resposta de referência validada do caso {idx:03d}.",
                "reference_contexts": [f"Contexto documental do caso {idx:03d}."] ,
                "source_documents": ["source.pdf"],
                "source_pages": [1],
                "expected_facts": [f"Fato do caso {idx:03d}"],
            }
            for idx in range(1, main_count + 1)
        ],
        "negative_cases": [
            {
                "id": f"NEG-{idx:03d}",
                "question": f"Pergunta sem evidência documental número {idx:03d}?",
                "reason_no_answer": "O corpus não contém informação sobre esse cenário.",
                "expected_behavior": "Declarar ausência de evidências sem inventar resposta ou fonte.",
            }
            for idx in range(1, negative_count + 1)
        ],
    }


def _write_dataset(path: Path, data: dict | None = None) -> Path:
    path.write_text(json.dumps(data or _dataset_data(), ensure_ascii=False), encoding="utf-8")
    return path


def _dataset(tmp_path: Path) -> EvaluationDataset:
    path = _write_dataset(tmp_path / "dataset.json")
    return load_evaluation_dataset(path, SCHEMA_PATH)


def _settings() -> dict:
    return {
        "providers": {
            "llm": {"provider": "openrouter", "model": "generator-test"},
            "embeddings": {"provider": "openrouter", "model": "embedding-test"},
            "evaluator": {"provider": "openrouter", "model": "evaluator-test", "temperature": 0.0},
        },
        "environment_variables": {"openrouter_api_key": "OPENROUTER_API_KEY"},
        "retrieval": {
            "top_k": 5,
            "bm25": {"candidate_k": 20},
            "vector": {"candidate_k": 20},
            "rrf": {"k": 60},
        },
        "generation": {
            "temperature": 0.2,
            "max_tokens": 2000,
            "context_max_tokens": 6000,
            "query_reformulation": {"enabled": False},
        },
        "chunking": {"strategy": "recursive", "max_tokens": 700, "overlap_tokens": 100},
        "evaluation": {
            "strategies": list(STRATEGIES),
            "metrics": list(METRIC_NAMES),
            "negative_cases": {"enabled": True, "minimum_cases": 5},
        },
    }


def test_dataset_loads_against_schema_and_fingerprints_content(tmp_path: Path):
    dataset = _dataset(tmp_path)
    assert len(dataset.main_cases) == 20
    assert len(dataset.negative_cases) == 5
    assert len(dataset.fingerprint) == 64
    assert dataset.fingerprint == _dataset(tmp_path).fingerprint


@pytest.mark.parametrize(
    "data",
    [
        _dataset_data(main_count=19),
        _dataset_data(negative_count=4),
    ],
)
def test_dataset_schema_rejects_insufficient_case_counts(tmp_path: Path, data: dict):
    path = _write_dataset(tmp_path / "dataset.json", data)
    with pytest.raises(EvaluationError, match="Dataset inválido"):
        load_evaluation_dataset(path, SCHEMA_PATH)


def test_dataset_rejects_duplicate_ids_and_missing_file(tmp_path: Path):
    data = _dataset_data()
    data["main_cases"][1]["id"] = data["main_cases"][0]["id"]
    path = _write_dataset(tmp_path / "duplicate.json", data)
    with pytest.raises(EvaluationError, match="identificadores duplicados"):
        load_evaluation_dataset(path, SCHEMA_PATH)

    with pytest.raises(EvaluationError, match="não encontrado"):
        load_evaluation_dataset(tmp_path / "missing.json", SCHEMA_PATH)


def test_dataset_source_documents_and_page_numbers_are_checked(tmp_path: Path):
    doc_path = tmp_path / "docs" / "source.pdf"
    doc_path.parent.mkdir()
    pdf = pymupdf.open()
    pdf.new_page()
    pdf.save(doc_path)
    pdf.close()
    dataset = _dataset(tmp_path)

    validate_source_documents(dataset, doc_path.parent)
    invalid_data = _dataset_data()
    invalid_data["main_cases"][0]["source_pages"] = [2]
    invalid = load_evaluation_dataset(
        _write_dataset(tmp_path / "invalid_page.json", invalid_data), SCHEMA_PATH
    )
    with pytest.raises(EvaluationError, match="excedem o total"):
        validate_source_documents(invalid, doc_path.parent)


def test_dataset_page_validation_supports_multiple_source_documents(tmp_path: Path):
    docs = tmp_path / "docs"
    docs.mkdir()
    for filename, page_count in (("source.pdf", 1), ("longer.pdf", 3)):
        pdf = pymupdf.open()
        for _ in range(page_count):
            pdf.new_page()
        pdf.save(docs / filename)
        pdf.close()

    data = _dataset_data()
    data["main_cases"][0]["source_documents"] = ["source.pdf", "longer.pdf"]
    data["main_cases"][0]["source_pages"] = [3]
    dataset = load_evaluation_dataset(
        _write_dataset(tmp_path / "multi_source.json", data), SCHEMA_PATH
    )
    validate_source_documents(dataset, docs)


class _FakeMetric:
    def __init__(self, value: float, fail: bool = False):
        self.value = value
        self.fail = fail
        self.inputs = []

    async def ascore(self, **kwargs):
        self.inputs.append(kwargs)
        if self.fail:
            raise RuntimeError("metric service unavailable")
        return SimpleNamespace(value=self.value)


def test_ragas_metrics_map_inputs_record_scores_and_keep_individual_failures():
    metrics = {name: _FakeMetric(0.75) for name in METRIC_NAMES}
    metrics["context_precision"] = _FakeMetric(0.0, fail=True)
    evaluator = RagasMetricEvaluator(_settings(), metrics=metrics)
    sample = {
        "user_input": "Pergunta de teste?",
        "response": "Resposta de teste.",
        "retrieved_contexts": ["Trecho recuperado."],
        "reference": "Resposta de referência.",
        "reference_contexts": ["Trecho de referência."],
    }

    result = evaluator.evaluate_samples([sample])

    assert result.scores[0]["faithfulness"] == 0.75
    assert result.scores[0]["response_relevancy"] == 0.75
    assert result.scores[0]["context_precision"] is None
    assert "RuntimeError" in result.errors[0]["context_precision"]
    assert metrics["context_recall"].inputs[0]["reference"] == sample["reference"]
    assert result.elapsed_ms[0] >= 0
    assert result.http_requests == 0


def test_installed_ragas_metric_factory_uses_expected_identifiers(monkeypatch):
    settings = load_settings()
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-only-placeholder")
    evaluator = RagasMetricEvaluator(settings)
    metrics, client, _ = evaluator._create_metrics([0])
    try:
        assert tuple(metrics) == METRIC_NAMES
        assert {name: metric.name for name, metric in metrics.items()} == {
            "faithfulness": "faithfulness",
            "response_relevancy": "response_relevancy",
            "context_precision": "context_precision",
            "context_recall": "context_recall",
        }
    finally:
        asyncio.run(client.close())


class _MockPipeline:
    def __init__(self, fail_first_bm25: bool = False):
        self.calls: list[tuple[str, str]] = []
        self.fail_first_bm25 = fail_first_bm25

    def query(self, question: str, strategy: str):
        self.calls.append((question, strategy))
        if self.fail_first_bm25 and question.endswith("001?") and strategy == "bm25":
            raise ProviderError("mock provider error")
        return RAGResult(
            question=question,
            answer="Resposta gerada com evidência [FONTE 1].",
            strategy=strategy,
            abstained=False,
            sources=[
                {
                    "chunk_id": "doc::chunk_0001",
                    "filename": "source.pdf",
                    "page_start": 1,
                    "page_end": 1,
                }
            ],
            retrieval_latency_ms=2.0,
            generation_latency_ms=3.0,
            retrieved_contexts=["Contexto recuperado real."],
            retrieval_rankings=[
                {
                    "chunk_id": "chunk-b",
                    "final_rank": 1,
                    "document": "source.pdf",
                    "page_start": 1,
                    "bm25_rank": 2 if strategy == "hybrid" else (1 if strategy == "bm25" else None),
                    "vector_rank": 1 if strategy != "bm25" else None,
                    "rrf_score": 0.03 if strategy == "hybrid" else None,
                    "used_in_context": True,
                }
            ],
            bm25_rankings=(
                [
                    {"rank": 1, "chunk_id": "chunk-a", "document": "a.pdf", "page_start": 1, "score": 8.0, "used_in_context": False},
                    {"rank": 2, "chunk_id": "chunk-b", "document": "source.pdf", "page_start": 1, "score": 4.0, "used_in_context": True},
                ] if strategy in ("bm25", "hybrid") else []
            ),
            vector_rankings=(
                [
                    {"rank": 1, "chunk_id": "chunk-b", "document": "source.pdf", "page_start": 1, "score": 0.9, "used_in_context": True},
                    {"rank": 2, "chunk_id": "chunk-c", "document": "c.pdf", "page_start": 3, "score": 0.7, "used_in_context": False},
                ] if strategy in ("vector", "hybrid") else []
            ),
            hybrid_rankings=(
                [
                    {
                        "final_rank": 1,
                        "chunk_id": "chunk-b",
                        "document": "source.pdf",
                        "page_start": 1,
                        "bm25_rank": 2,
                        "vector_rank": 1,
                        "rrf_score": 0.03,
                        "used_in_context": True,
                    }
                ] if strategy == "hybrid" else []
            ),
        )


class _MockEvaluator:
    def __init__(self):
        self.batches: list[int] = []

    def evaluate_samples(self, samples):
        self.batches.append(len(samples))
        return MetricBatchResult(
            scores=[{name: 0.8 for name in METRIC_NAMES} for _ in samples],
            errors=[{} for _ in samples],
            elapsed_ms=[4.0 for _ in samples],
            http_requests=2 * len(samples),
        )


def test_runner_executes_paired_strategies_and_negatives_only_hybrid(tmp_path: Path):
    dataset = _dataset(tmp_path)
    pipeline = _MockPipeline()
    evaluator = _MockEvaluator()
    run = run_evaluation(pipeline, dataset, _settings(), evaluator, corpus_id="corpus-hash")

    assert len(run["results"]) == 20 * 3
    assert len(run["negative_results"]) == 5
    assert len(pipeline.calls) == 20 * 3 + 5
    assert evaluator.batches == [20, 20, 20]
    assert all(row["status"] == "completed" for row in run["results"])
    assert all(item["strategy"] == "hybrid" for item in run["negative_results"])
    assert all(item["human_review"] == "pending" for item in run["negative_results"])
    hybrid_case = next(
        row for row in run["results"]
        if row["case_id"] == "EV-001" and row["strategy"] == "hybrid"
    )
    assert [item["chunk_id"] for item in hybrid_case["bm25_rankings"]] == ["chunk-a", "chunk-b"]
    assert [item["chunk_id"] for item in hybrid_case["vector_rankings"]] == ["chunk-b", "chunk-c"]
    assert [item["chunk_id"] for item in hybrid_case["hybrid_rankings"]] == ["chunk-b"]
    assert hybrid_case["bm25_rankings"][0]["used_in_context"] is False
    assert run["aggregates"]["hybrid"]["metrics"]["faithfulness"]["mean"] == 0.8
    assert run["aggregates"]["by_category"][CATEGORIES[0]]["hybrid"]["metrics"]["faithfulness"]["mean"] == 0.8
    assert run["metadata"]["corpus_fingerprint"] == "corpus-hash"


def test_runner_records_provider_failures_without_zero_scores(tmp_path: Path):
    dataset = _dataset(tmp_path)
    run = run_evaluation(
        _MockPipeline(fail_first_bm25=True), dataset, _settings(), _MockEvaluator()
    )
    failed = next(row for row in run["results"] if row["case_id"] == "EV-001" and row["strategy"] == "bm25")
    assert failed["status"] == "failed"
    assert failed["error_type"] == "ProviderError"
    assert failed["scores"] == {name: None for name in METRIC_NAMES}
    assert run["aggregates"]["bm25"]["failed_count"] == 1
    assert run["status"] == "partial"


def test_runner_records_batch_failure_duration_once(tmp_path: Path):
    class FailingBatchEvaluator:
        def evaluate_samples(self, samples):
            time.sleep(0.01)
            raise RuntimeError("mock batch failure")

    run = run_evaluation(
        _MockPipeline(), _dataset(tmp_path), _settings(), FailingBatchEvaluator()
    )

    failures = run["metadata"]["evaluation_batch_failures"]
    assert len(failures) == 3
    assert all(len(failure["case_ids"]) == 20 for failure in failures)
    assert run["metadata"]["total_evaluation_latency_ms"] == pytest.approx(
        sum(failure["elapsed_ms"] for failure in failures)
    )
    assert all(
        row["evaluation_latency_ms"] is None
        for row in run["results"]
        if row["status"] == "partial"
    )


def test_report_writer_generates_html_json_csv_and_metadata(tmp_path: Path):
    dataset = _dataset(tmp_path)
    run = run_evaluation(_MockPipeline(), dataset, _settings(), _MockEvaluator())

    output = write_evaluation_reports(run, tmp_path / "reports")

    assert {path.name for path in output.iterdir()} == {
        "report.html", "results.json", "results.csv", "metadata.json"
    }
    report = (output / "report.html").read_text(encoding="utf-8")
    assert "Resultados agregados por estratégia" in report
    assert "Resultados agregados por categoria" in report
    assert "Inspeção dos rankings por caso" in report
    assert "chunk-a" in report and "chunk-c" in report
    assert "Contexto recuperado real." not in report
    with (output / "results.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 65
    assert rows[-1]["record_type"] == "negative"
    results = json.loads((output / "results.json").read_text(encoding="utf-8"))
    assert len(results["results"]) == 60
    assert len(results["negative_results"]) == 5
    hybrid_case = next(
        row for row in results["results"]
        if row["case_id"] == "EV-001" and row["strategy"] == "hybrid"
    )
    assert hybrid_case["bm25_rankings"][0]["chunk_id"] == "chunk-a"
    assert hybrid_case["vector_rankings"][1]["chunk_id"] == "chunk-c"
    with (output / "results.csv").open(encoding="utf-8-sig", newline="") as stream:
        csv_rows = list(csv.DictReader(stream))
    csv_hybrid_case = next(
        row for row in csv_rows
        if row["case_id"] == "EV-001" and row["strategy"] == "hybrid"
    )
    assert json.loads(csv_hybrid_case["bm25_rankings"])[0]["chunk_id"] == "chunk-a"
    assert json.loads(csv_hybrid_case["vector_rankings"])[1]["chunk_id"] == "chunk-c"


def _index_fixture(root: Path, current_documents, bm25_documents, vector_documents):
    from deviabot.ingestion.pdf_extractor import build_document_id

    root.mkdir(parents=True, exist_ok=True)
    for filename in current_documents:
        pdf = pymupdf.open()
        pdf.new_page()
        pdf.save(root / filename)
        pdf.close()

    def make_chunk(filename):
        path = root / filename
        file_hash = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else "extra-hash"
        document_id = build_document_id(filename)
        return DocumentChunk(
            f"{document_id}::chunk_0000",
            document_id,
            filename,
            1,
            "real text",
            {
                "file_hash": file_hash,
                "document_id": document_id,
                "source_path": filename,
                "filename": Path(filename).name,
                "page_start": 1,
                "page_end": 1,
            },
        )

    bm25_chunks = [make_chunk(name) for name in bm25_documents]
    vector_chunks = [make_chunk(name) for name in vector_documents]
    collection = SimpleNamespace(
        metadata={"embedding_model": "embedding-test"},
        get=lambda include: {
            "ids": [chunk.chunk_id for chunk in vector_chunks],
            "metadatas": [chunk.metadata for chunk in vector_chunks],
        },
    )
    pipeline = SimpleNamespace(
        retriever=SimpleNamespace(
            bm25_retriever=SimpleNamespace(_chunks=bm25_chunks),
            vector_retriever=SimpleNamespace(_collection=collection),
        )
    )
    return root, pipeline


def test_index_alignment_checks_chunk_sets_hashes_and_embedding_model(tmp_path: Path):
    from deviabot.ingestion.pdf_extractor import build_document_id

    pdf_path = tmp_path / "documents" / "source.pdf"
    pdf_path.parent.mkdir()
    pdf = pymupdf.open()
    pdf.new_page()
    pdf.save(pdf_path)
    pdf.close()
    file_hash = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    chunk = DocumentChunk(
        "source::chunk_0000",
        build_document_id("source.pdf"),
        "source.pdf",
        1,
        "real text",
        {"file_hash": file_hash},
    )
    vector_collection = SimpleNamespace(
        metadata={"embedding_model": "embedding-test"},
        get=lambda include: {
            "ids": [chunk.chunk_id],
            "metadatas": [{
                "document_id": chunk.document_id,
                "source_path": "source.pdf",
                "file_hash": file_hash,
            }],
        },
    )
    pipeline = SimpleNamespace(
        retriever=SimpleNamespace(
            bm25_retriever=SimpleNamespace(_chunks=[chunk]),
            vector_retriever=SimpleNamespace(_collection=vector_collection),
        )
    )

    summary = validate_index_alignment(pipeline, pdf_path.parent, "embedding-test")
    assert summary["chunk_count"] == 1
    assert summary["document_count"] == 1

    with pytest.raises(EvaluationError, match="não corresponde"):
        validate_index_alignment(pipeline, pdf_path.parent, "wrong-model")


def test_index_alignment_rejects_new_pdf_missing_from_both_indices(tmp_path: Path):
    docs, pipeline = _index_fixture(
        tmp_path / "documents", ["source.pdf", "new.pdf"], ["source.pdf"], ["source.pdf"]
    )
    with pytest.raises(EvaluationError, match="new_"):
        validate_index_alignment(pipeline, docs, "embedding-test")


def test_index_alignment_rejects_document_missing_from_vector_index(tmp_path: Path):
    docs, pipeline = _index_fixture(
        tmp_path / "documents", ["source.pdf"], ["source.pdf"], []
    )
    with pytest.raises(EvaluationError, match="vetorial ausentes"):
        validate_index_alignment(pipeline, docs, "embedding-test")


def test_index_alignment_rejects_extra_document_in_bm25_index(tmp_path: Path):
    docs, pipeline = _index_fixture(
        tmp_path / "documents", ["source.pdf"], ["source.pdf", "extra.pdf"], ["source.pdf"]
    )
    with pytest.raises(EvaluationError, match="extras"):
        validate_index_alignment(pipeline, docs, "embedding-test")


def test_index_alignment_rejects_divergent_document_sets_between_indices(tmp_path: Path):
    docs, pipeline = _index_fixture(
        tmp_path / "documents",
        ["first.pdf", "second.pdf"],
        ["first.pdf"],
        ["second.pdf"],
    )
    with pytest.raises(EvaluationError, match="divergência entre índices"):
        validate_index_alignment(pipeline, docs, "embedding-test")


def test_index_alignment_rejects_document_id_inconsistent_with_source_path(tmp_path: Path):
    from deviabot.ingestion.pdf_extractor import build_document_id

    docs, pipeline = _index_fixture(
        tmp_path / "documents", ["source.pdf"], ["source.pdf"], ["source.pdf"]
    )
    chunk = pipeline.retriever.bm25_retriever._chunks[0]
    pipeline.retriever.bm25_retriever._chunks[0] = DocumentChunk(
        chunk_id=chunk.chunk_id,
        document_id=build_document_id("other.pdf"),
        source_path=chunk.source_path,
        page_number=chunk.page_number,
        text=chunk.text,
        metadata=chunk.metadata,
    )
    with pytest.raises(EvaluationError, match="ID inconsistente no BM25"):
        validate_index_alignment(pipeline, docs, "embedding-test")
