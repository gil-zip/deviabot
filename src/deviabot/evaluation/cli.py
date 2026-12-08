"""Command-line entry point for the formal RAG evaluation."""

import argparse
from pathlib import Path
import sys
from typing import Sequence

from deviabot.core.config import get_project_root, load_settings
from deviabot.core.exceptions import DevIABotError, EvaluationError
from deviabot.evaluation.dataset import load_evaluation_dataset, validate_source_documents
from deviabot.evaluation.metrics import RagasMetricEvaluator
from deviabot.evaluation.reports import write_evaluation_reports
from deviabot.evaluation.runner import (
    corpus_fingerprint,
    run_evaluation,
    validate_index_alignment,
)
from deviabot.generation.rag_pipeline import build_rag_pipeline_from_settings


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Executa a avaliação formal RAGAS do DevIABot.")
    parser.add_argument("--dataset", help="Caminho do dataset JSON (padrão da configuração).")
    parser.add_argument("--reports-dir", help="Diretório de saída (padrão da configuração).")
    args = parser.parse_args(argv)

    root = get_project_root()
    try:
        settings = load_settings()
        dataset_path = _resolve_path(root, args.dataset or settings["evaluation"]["dataset_path"])
        schema_path = root / "data" / "evaluation" / "evaluation_dataset.schema.json"
        dataset = load_evaluation_dataset(dataset_path, schema_path)
        validate_source_documents(dataset, _resolve_path(root, settings["paths"]["documents"]))

        bm25_path = root / "data" / "processed" / "bm25_corpus.json"
        chroma_path = _resolve_path(root, settings["vector_store"]["persist_directory"])
        if not bm25_path.is_file() or not chroma_path.is_dir():
            missing = [str(path) for path, exists in ((bm25_path, bm25_path.is_file()), (chroma_path, chroma_path.is_dir())) if not exists]
            raise EvaluationError("Índices do corpus não preparados: " + "; ".join(missing))

        pipeline = build_rag_pipeline_from_settings(settings=settings, root_dir=root)
        index_metadata = validate_index_alignment(
            pipeline,
            _resolve_path(root, settings["paths"]["documents"]),
            settings["providers"]["embeddings"]["model"],
        )
        corpus_id = corpus_fingerprint(
            _resolve_path(root, settings["paths"]["documents"]), bm25_path
        )
        run = run_evaluation(
            pipeline=pipeline,
            dataset=dataset,
            settings=settings,
            metric_evaluator=RagasMetricEvaluator(settings),
            corpus_id=corpus_id,
            index_metadata=index_metadata,
        )
        reports_root = _resolve_path(root, args.reports_dir or settings["paths"]["reports"])
        output_directory = write_evaluation_reports(run, reports_root)
        print(f"Execução {run['run_id']} concluída com estado: {run['status']}")
        print(f"Relatórios: {output_directory}")
        return 0 if run["status"] == "completed" else 2
    except (EvaluationError, DevIABotError) as exc:
        print(f"Avaliação não executada: {exc}", file=sys.stderr)
        return 2


def _resolve_path(root: Path, value: str | Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else root / path
