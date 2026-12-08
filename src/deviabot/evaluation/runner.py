"""Controlled paired evaluation runner for the three DevIABot RAG strategies."""

from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import statistics
from typing import Any, Protocol
import uuid

from deviabot.core.exceptions import EvaluationError
from deviabot.evaluation.dataset import EvaluationDataset
from deviabot.evaluation.metrics import METRIC_NAMES, MetricBatchResult, RagasMetricEvaluator

STRATEGIES = ("bm25", "vector", "hybrid")


class MetricEvaluator(Protocol):
    def evaluate_samples(self, samples: list[dict[str, Any]]) -> MetricBatchResult: ...


def corpus_fingerprint(documents_directory: Path | str, bm25_corpus_path: Path | str) -> str:
    """Fingerprint real source PDFs and the lexical index used by the pipeline."""
    documents_root = Path(documents_directory)
    bm25_path = Path(bm25_corpus_path)
    if not documents_root.is_dir():
        raise EvaluationError(f"Corpus documental não encontrado: {documents_root}")
    if not bm25_path.is_file():
        raise EvaluationError(f"Índice BM25 não encontrado: {bm25_path}")

    digest = hashlib.sha256()
    for path in sorted(documents_root.rglob("*.pdf")):
        digest.update(path.relative_to(documents_root).as_posix().encode("utf-8"))
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    digest.update(hashlib.sha256(bm25_path.read_bytes()).digest())
    return digest.hexdigest()


def validate_index_alignment(
    pipeline: Any,
    documents_directory: Path | str,
    expected_embedding_model: str,
) -> dict[str, Any]:
    """Verify BM25/vector chunk identity and source-file hashes before an experiment."""
    from deviabot.ingestion.pdf_extractor import build_document_id

    bm25_chunks = getattr(pipeline.retriever.bm25_retriever, "_chunks", None)
    vector_collection = getattr(pipeline.retriever.vector_retriever, "_collection", None)
    if bm25_chunks is None or vector_collection is None:
        raise EvaluationError("Não foi possível inspecionar os índices BM25 e ChromaDB.")

    bm25_by_id = {chunk.chunk_id: chunk for chunk in bm25_chunks}
    try:
        vector_data = vector_collection.get(include=["metadatas"])
    except Exception as exc:
        raise EvaluationError(f"Não foi possível ler os metadados ChromaDB: {exc}") from exc
    vector_ids = set(vector_data.get("ids") or [])

    collection_metadata = vector_collection.metadata or {}
    indexed_embedding_model = collection_metadata.get("embedding_model")
    if indexed_embedding_model != expected_embedding_model:
        raise EvaluationError(
            "O modelo de embeddings do índice ChromaDB não corresponde à configuração: "
            f"indexado={indexed_embedding_model!r}, configurado={expected_embedding_model!r}."
        )

    docs_root = Path(documents_directory)
    current_hashes: dict[str, str] = {}
    for path in docs_root.rglob("*.pdf"):
        relative = path.relative_to(docs_root).as_posix()
        document_id = build_document_id(relative)
        current_hashes[document_id] = hashlib.sha256(path.read_bytes()).hexdigest()

    bm25_hashes: dict[str, str] = {}
    for chunk in bm25_chunks:
        source_path = str(chunk.source_path or "").replace("\\", "/")
        source_document_id = build_document_id(source_path) if source_path else ""
        if source_document_id != chunk.document_id:
            raise EvaluationError(
                f"ID inconsistente no BM25: chunk {chunk.chunk_id} associa "
                f"documento {chunk.document_id!r} a origem {source_path!r}."
            )
        file_hash = str(chunk.metadata.get("file_hash") or "")
        if not file_hash:
            raise EvaluationError(f"Chunk {chunk.chunk_id} não possui hash do PDF de origem.")
        prior_hash = bm25_hashes.setdefault(chunk.document_id, file_hash)
        if prior_hash != file_hash:
            raise EvaluationError(
                f"O BM25 contém hashes de origem divergentes para {chunk.document_id}."
            )

    vector_hashes: dict[str, str] = {}
    vector_metadatas = vector_data.get("metadatas") or []
    if len(vector_metadatas) != len(vector_data.get("ids") or []):
        raise EvaluationError("O ChromaDB não retornou metadados para todos os chunks.")
    for item in vector_metadatas:
        metadata = item or {}
        document_id = str(metadata.get("document_id") or "")
        source_path = str(metadata.get("source_path") or "").replace("\\", "/")
        source_document_id = build_document_id(source_path) if source_path else ""
        if not document_id or source_document_id != document_id:
            raise EvaluationError(
                "ID inconsistente no ChromaDB: "
                f"documento={document_id!r}, origem={source_path!r}."
            )
        file_hash = str(metadata.get("file_hash") or "")
        if not file_hash:
            raise EvaluationError(f"Metadado vetorial sem hash de origem para {document_id}.")
        prior_hash = vector_hashes.setdefault(document_id, file_hash)
        if prior_hash != file_hash:
            raise EvaluationError(
                f"O ChromaDB contém hashes de origem divergentes para {document_id}."
            )

    current_ids = set(current_hashes)
    bm25_ids = set(bm25_hashes)
    vector_document_ids = set(vector_hashes)
    if current_ids != bm25_ids or current_ids != vector_document_ids:
        def format_ids(ids: set[str]) -> str:
            return ", ".join(sorted(ids)) or "nenhum"

        differences = (
            f"BM25 ausentes=[{format_ids(current_ids - bm25_ids)}], "
            f"extras=[{format_ids(bm25_ids - current_ids)}]; "
            f"vetorial ausentes=[{format_ids(current_ids - vector_document_ids)}], "
            f"extras=[{format_ids(vector_document_ids - current_ids)}]"
        )
        if bm25_ids != vector_document_ids:
            differences += (
                "; divergência entre índices: "
                f"somente BM25=[{format_ids(bm25_ids - vector_document_ids)}], "
                f"somente vetorial=[{format_ids(vector_document_ids - bm25_ids)}]"
            )
        raise EvaluationError(
            "Corpus e índices representam conjuntos de documentos diferentes. "
            + differences
        )

    for document_id, current_hash in current_hashes.items():
        if bm25_hashes[document_id] != current_hash:
            raise EvaluationError(
                f"O PDF de origem de {document_id} mudou desde a indexação; reindexe o corpus."
            )
        if vector_hashes[document_id] != current_hash:
            raise EvaluationError(
                f"Hash vetorial divergente para {document_id}; reindexe o corpus."
            )

    if set(bm25_by_id) != vector_ids:
        raise EvaluationError(
            "Os índices BM25 e ChromaDB não contêm os mesmos identificadores de chunks."
        )

    return {
        "chunk_count": len(bm25_by_id),
        "document_count": len(bm25_hashes),
        "embedding_model": indexed_embedding_model,
    }


def run_evaluation(
    pipeline: Any,
    dataset: EvaluationDataset,
    settings: dict[str, Any],
    metric_evaluator: MetricEvaluator | None = None,
    corpus_id: str = "not-recorded",
    index_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run each main case in all strategies, then negatives using hybrid only."""
    evaluation_cfg = settings.get("evaluation", {})
    configured_strategies = tuple(evaluation_cfg.get("strategies", STRATEGIES))
    if set(configured_strategies) != set(STRATEGIES):
        raise EvaluationError(
            "A avaliação exige exatamente as estratégias configuradas bm25, vector e hybrid."
        )
    configured_metrics = set(evaluation_cfg.get("metrics", METRIC_NAMES))
    if configured_metrics != set(METRIC_NAMES):
        raise EvaluationError(
            "A avaliação formal exige as quatro métricas RAGAS configuradas: "
            + ", ".join(METRIC_NAMES)
        )
    evaluator = metric_evaluator or RagasMetricEvaluator(settings)

    started_at = datetime.now(timezone.utc)
    run_id = started_at.strftime("%Y%m%dT%H%M%SZ") + "_" + uuid.uuid4().hex[:8]
    results: list[dict[str, Any]] = []
    negative_results: list[dict[str, Any]] = []
    evaluation_batch_failures: list[dict[str, Any]] = []
    total_evaluation_ms = 0.0
    evaluator_requests = 0

    for strategy in STRATEGIES:
        pending_metric_rows: list[tuple[dict[str, Any], dict[str, Any]]] = []
        for case in dataset.main_cases:
            row: dict[str, Any] = {
                "case_id": case["id"],
                "category": case["category"],
                "question": case["question"],
                "strategy": strategy,
                "reference": case["reference"],
                "reference_contexts": case["reference_contexts"],
                "source_documents_expected": case["source_documents"],
                "source_pages_expected": case["source_pages"],
                "expected_facts": case["expected_facts"],
                "response": None,
                "retrieved_contexts": [],
                "sources": [],
                "rankings": [],
                "bm25_rankings": [],
                "vector_rankings": [],
                "hybrid_rankings": [],
                "scores": {name: None for name in METRIC_NAMES},
                "metric_errors": {},
                "retrieval_latency_ms": None,
                "generation_latency_ms": None,
                "evaluation_latency_ms": None,
                "generation_usage": {},
                "embedding_requests": 0,
                "status": "failed",
                "error_type": None,
                "error": None,
            }
            try:
                rag_result = pipeline.query(case["question"], strategy=strategy)
                row.update(
                    {
                        "response": rag_result.answer,
                        "retrieved_contexts": list(getattr(rag_result, "retrieved_contexts", [])),
                        "sources": rag_result.sources,
                        "rankings": list(getattr(rag_result, "retrieval_rankings", [])),
                        "bm25_rankings": list(getattr(rag_result, "bm25_rankings", [])),
                        "vector_rankings": list(getattr(rag_result, "vector_rankings", [])),
                        "hybrid_rankings": list(getattr(rag_result, "hybrid_rankings", [])),
                        "retrieval_latency_ms": rag_result.retrieval_latency_ms,
                        "generation_latency_ms": rag_result.generation_latency_ms,
                        "generation_usage": rag_result.usage,
                        "embedding_requests": int(strategy in ("vector", "hybrid")),
                        "abstained": rag_result.abstained,
                        "status": "generated",
                    }
                )
                sample = {
                    "user_input": case["question"],
                    "response": rag_result.answer,
                    "retrieved_contexts": row["retrieved_contexts"],
                    "reference": case["reference"],
                    "reference_contexts": case["reference_contexts"],
                }
                pending_metric_rows.append((row, sample))
            except Exception as exc:
                row["error_type"] = type(exc).__name__
                row["error"] = _safe_error(exc, settings)
            results.append(row)

        if pending_metric_rows:
            metric_start = datetime.now(timezone.utc)
            try:
                metric_result = evaluator.evaluate_samples(
                    [sample for _, sample in pending_metric_rows]
                )
                evaluator_requests += metric_result.http_requests
                for index, (row, _) in enumerate(pending_metric_rows):
                    row["scores"] = metric_result.scores[index]
                    row["metric_errors"] = metric_result.errors[index]
                    row["evaluation_latency_ms"] = metric_result.elapsed_ms[index]
                    total_evaluation_ms += metric_result.elapsed_ms[index]
                    if row["metric_errors"] or any(
                        row["scores"].get(name) is None for name in METRIC_NAMES
                    ):
                        row["status"] = "partial"
                    else:
                        row["status"] = "completed"
            except Exception as exc:
                fallback_elapsed = round(
                    (datetime.now(timezone.utc) - metric_start).total_seconds() * 1000, 2
                )
                batch_error = f"{type(exc).__name__}: {_safe_error(exc, settings)}"
                evaluation_batch_failures.append(
                    {
                        "strategy": strategy,
                        "case_ids": [row["case_id"] for row, _ in pending_metric_rows],
                        "elapsed_ms": fallback_elapsed,
                        "error": batch_error,
                    }
                )
                total_evaluation_ms += fallback_elapsed
                for row, _ in pending_metric_rows:
                    row["status"] = "partial"
                    row["metric_errors"] = {"batch": batch_error}
                    row["evaluation_latency_ms"] = None

    if evaluation_cfg.get("negative_cases", {}).get("enabled", True):
        for case in dataset.negative_cases:
            item = {
                "case_id": case["id"],
                "question": case["question"],
                "reason_no_answer": case["reason_no_answer"],
                "expected_behavior": case["expected_behavior"],
                "strategy": "hybrid",
                "response": None,
                "abstained": None,
                "retrieved_contexts": [],
                "sources": [],
                "rankings": [],
                "bm25_rankings": [],
                "vector_rankings": [],
                "hybrid_rankings": [],
                "retrieval_latency_ms": None,
                "generation_latency_ms": None,
                "status": "failed",
                "error_type": None,
                "error": None,
                "human_review": "pending",
                "embedding_requests": 0,
            }
            try:
                rag_result = pipeline.query(case["question"], strategy="hybrid")
                item.update(
                    {
                        "response": rag_result.answer,
                        "abstained": rag_result.abstained,
                        "retrieved_contexts": list(getattr(rag_result, "retrieved_contexts", [])),
                        "sources": rag_result.sources,
                        "rankings": list(getattr(rag_result, "retrieval_rankings", [])),
                        "bm25_rankings": list(getattr(rag_result, "bm25_rankings", [])),
                        "vector_rankings": list(getattr(rag_result, "vector_rankings", [])),
                        "hybrid_rankings": list(getattr(rag_result, "hybrid_rankings", [])),
                        "retrieval_latency_ms": rag_result.retrieval_latency_ms,
                        "generation_latency_ms": rag_result.generation_latency_ms,
                        "embedding_requests": 1,
                        "status": "completed",
                    }
                )
            except Exception as exc:
                item["error_type"] = type(exc).__name__
                item["error"] = _safe_error(exc, settings)
            negative_results.append(item)

    aggregates = _aggregate_results(results)
    end_time = datetime.now(timezone.utc)
    metadata = _build_metadata(
        settings=settings,
        dataset=dataset,
        run_id=run_id,
        started_at=started_at,
        completed_at=end_time,
        corpus_id=corpus_id,
        results=results,
        negative_results=negative_results,
        evaluator_requests=evaluator_requests,
        total_evaluation_ms=round(total_evaluation_ms, 2),
        evaluation_batch_failures=evaluation_batch_failures,
        index_metadata=index_metadata or {},
    )
    return {
        "run_id": run_id,
        "status": _run_status(results + negative_results),
        "metadata": metadata,
        "results": results,
        "aggregates": aggregates,
        "negative_results": negative_results,
    }


def _aggregate_results(results: list[dict[str, Any]]) -> dict[str, Any]:
    aggregate: dict[str, Any] = {}
    for strategy in STRATEGIES:
        strategy_rows = [row for row in results if row["strategy"] == strategy]
        metrics: dict[str, Any] = {}
        for name in METRIC_NAMES:
            values = [
                row["scores"].get(name)
                for row in strategy_rows
                if isinstance(row["scores"].get(name), (int, float))
            ]
            metrics[name] = {
                "mean": statistics.mean(values) if values else None,
                "median": statistics.median(values) if values else None,
                "stdev": statistics.stdev(values) if len(values) > 1 else None,
                "valid_count": len(values),
            }
        aggregate[strategy] = {
            "metrics": metrics,
            "completed_count": sum(row["status"] == "completed" for row in strategy_rows),
            "partial_count": sum(row["status"] == "partial" for row in strategy_rows),
            "failed_count": sum(row["status"] == "failed" for row in strategy_rows),
            "mean_retrieval_latency_ms": _mean(row["retrieval_latency_ms"] for row in strategy_rows),
            "mean_generation_latency_ms": _mean(row["generation_latency_ms"] for row in strategy_rows),
        }
    categories = sorted({row["category"] for row in results})
    aggregate["by_category"] = {
        category: {
            strategy: _aggregate_strategy_rows(
                [
                    row for row in results
                    if row["category"] == category and row["strategy"] == strategy
                ]
            )
            for strategy in STRATEGIES
        }
        for category in categories
    }
    return aggregate


def _aggregate_strategy_rows(strategy_rows: list[dict[str, Any]]) -> dict[str, Any]:
    metrics: dict[str, Any] = {}
    for name in METRIC_NAMES:
        values = [
            row["scores"].get(name)
            for row in strategy_rows
            if isinstance(row["scores"].get(name), (int, float))
        ]
        metrics[name] = {
            "mean": statistics.mean(values) if values else None,
            "median": statistics.median(values) if values else None,
            "stdev": statistics.stdev(values) if len(values) > 1 else None,
            "valid_count": len(values),
        }
    return {
        "metrics": metrics,
        "completed_count": sum(row["status"] == "completed" for row in strategy_rows),
        "partial_count": sum(row["status"] == "partial" for row in strategy_rows),
        "failed_count": sum(row["status"] == "failed" for row in strategy_rows),
        "mean_retrieval_latency_ms": _mean(
            row["retrieval_latency_ms"] for row in strategy_rows
        ),
        "mean_generation_latency_ms": _mean(
            row["generation_latency_ms"] for row in strategy_rows
        ),
    }


def _mean(values) -> float | None:
    usable = [value for value in values if isinstance(value, (int, float))]
    return statistics.mean(usable) if usable else None


def _safe_error(exc: Exception, settings: dict[str, Any]) -> str:
    import os

    env_name = settings.get("environment_variables", {}).get("openrouter_api_key", "")
    secret = os.getenv(env_name, "") if env_name else ""
    message = str(exc)
    return message.replace(secret, "[REDACTED]") if secret else message


def _generation_prompt_fingerprint() -> str:
    from deviabot.generation.prompts import SYSTEM_PROMPT

    return hashlib.sha256(SYSTEM_PROMPT.encode("utf-8")).hexdigest()


def _run_status(results: list[dict[str, Any]]) -> str:
    states = [row["status"] for row in results]
    if states and all(state == "completed" for state in states):
        return "completed"
    if any(state != "failed" for state in states):
        return "partial"
    return "failed"


def _build_metadata(
    settings: dict[str, Any],
    dataset: EvaluationDataset,
    run_id: str,
    started_at: datetime,
    completed_at: datetime,
    corpus_id: str,
    results: list[dict[str, Any]],
    negative_results: list[dict[str, Any]],
    evaluator_requests: int,
    total_evaluation_ms: float,
    evaluation_batch_failures: list[dict[str, Any]],
    index_metadata: dict[str, Any],
) -> dict[str, Any]:
    retrieval_cfg = settings["retrieval"]
    generation_cfg = settings["generation"]
    evaluation_cfg = settings["evaluation"]
    try:
        ragas_version = importlib.metadata.version("ragas")
    except importlib.metadata.PackageNotFoundError:
        ragas_version = "unknown"
    try:
        import yaml
        from deviabot.core.config import get_project_root

        manifest = yaml.safe_load((get_project_root() / "manifest.yaml").read_text(encoding="utf-8"))
        app_version = str(manifest["project"]["version"])
    except (ImportError, OSError, KeyError, TypeError):
        app_version = "unknown"

    generation_usage = [row.get("generation_usage", {}) for row in results]
    token_usage = Counter()
    for usage in generation_usage:
        token_usage.update({key: int(value) for key, value in usage.items()})

    return {
        "run_id": run_id,
        "started_at": started_at.isoformat(),
        "completed_at": completed_at.isoformat(),
        "status": _run_status(results + negative_results),
        "application_version": app_version,
        "python_version": platform.python_version(),
        "dataset_path": str(dataset.path),
        "dataset_schema_version": dataset.schema_version,
        "dataset_fingerprint": dataset.fingerprint,
        "main_case_count": len(dataset.main_cases),
        "negative_case_count": len(dataset.negative_cases),
        "corpus_fingerprint": corpus_id,
        "index_metadata": index_metadata,
        "generator": {
            "provider": settings["providers"]["llm"]["provider"],
            "model": settings["providers"]["llm"]["model"],
            "temperature": generation_cfg["temperature"],
            "max_tokens": generation_cfg["max_tokens"],
            "context_max_tokens": generation_cfg["context_max_tokens"],
            "prompt_id": "deviabot.generation.prompts.SYSTEM_PROMPT",
            "prompt_fingerprint": _generation_prompt_fingerprint(),
            "query_reformulation": settings["generation"].get("query_reformulation", {}),
        },
        "chunking": settings.get("chunking", {}),
        "embeddings": {
            "provider": settings["providers"]["embeddings"]["provider"],
            "model": settings["providers"]["embeddings"]["model"],
        },
        "evaluator": {
            "provider": settings["providers"]["evaluator"]["provider"],
            "model": settings["providers"]["evaluator"]["model"],
            "temperature": settings["providers"]["evaluator"].get("temperature", 0.0),
            "ragas_version": ragas_version,
            "metrics": list(METRIC_NAMES),
        },
        "retrieval": {
            "strategies": list(STRATEGIES),
            "top_k": retrieval_cfg["top_k"],
            "bm25_candidate_k": retrieval_cfg["bm25"]["candidate_k"],
            "vector_candidate_k": retrieval_cfg["vector"]["candidate_k"],
            "rrf_k": retrieval_cfg["rrf"]["k"],
        },
        "evaluation": evaluation_cfg,
        "request_counts": {
            "generation_calls": sum(
                row.get("response") is not None and not row.get("abstained", False)
                for row in results
            ),
            "evaluation_http_requests": evaluator_requests,
            "embedding_requests": sum(row.get("embedding_requests", 0) for row in results + negative_results),
            "metric_evaluations": sum(
                len(row.get("scores", {})) for row in results if row.get("response") is not None
            ),
            "negative_generation_calls": sum(
                row.get("response") is not None and not row.get("abstained", False)
                for row in negative_results
            ),
        },
        "generation_token_usage": dict(token_usage),
        "total_evaluation_latency_ms": total_evaluation_ms,
        "evaluation_batch_failures": evaluation_batch_failures,
        "result_counts": {
            "main_completed": sum(row["status"] == "completed" for row in results),
            "main_partial": sum(row["status"] == "partial" for row in results),
            "main_failed": sum(row["status"] == "failed" for row in results),
            "negative_completed": sum(row["status"] == "completed" for row in negative_results),
            "negative_failed": sum(row["status"] == "failed" for row in negative_results),
        },
    }
