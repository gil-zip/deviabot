"""Controlled PDF ingestion and indexing pipeline."""

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import time
from typing import Any

from deviabot.core.config import get_api_key, get_project_root, load_settings
from deviabot.core.logging import setup_logging
from deviabot.generation.openrouter_embeddings import OpenRouterEmbeddingProvider
from deviabot.generation.providers import EmbeddingProvider
from deviabot.ingestion.bm25_store import BM25CorpusStore
from deviabot.ingestion.chunker import TiktokenTokenizer, chunk_document
from deviabot.ingestion.pdf_extractor import discover_pdfs, extract_pdf
from deviabot.ingestion.vector_store import ChromaVectorStore


@dataclass
class DocumentIngestionRecord:
    """Per-document ingestion outcome."""

    source_path: str
    document_id: str
    file_hash: str
    status: str
    page_count: int = 0
    extracted_pages: int = 0
    chunks_count: int = 0
    embeddings_count: int = 0
    duration_seconds: float = 0.0
    error_message: str | None = None


@dataclass
class IngestionSummary:
    """Aggregated summary of a pipeline execution."""

    discovered_pdfs: int = 0
    processed_pdfs: int = 0
    skipped_up_to_date: int = 0
    ignored_no_text: int = 0
    failed_pdfs: int = 0
    total_pages: int = 0
    total_chunks_generated: int = 0
    total_embeddings_generated: int = 0
    chroma_total_chunks: int = 0
    bm25_total_chunks: int = 0
    embedding_dimension: int | None = None
    duration_seconds: float = 0.0
    documents: list[DocumentIngestionRecord] = field(default_factory=list)


def run_ingestion(
    settings: dict[str, Any] | None = None,
    embedding_provider: EmbeddingProvider | None = None,
    root_dir: Path | None = None,
    force_reindex: bool = False,
) -> IngestionSummary:
    """Execute controlled ingestion over documents in the configured documents directory."""
    start_time = time.perf_counter()
    cfg = settings or load_settings()
    root = root_dir or get_project_root()

    secret_vars = list(cfg.get("environment_variables", {}).values())
    logger = setup_logging(cfg.get("logging"), logger_name="deviabot.ingestion", secret_env_vars=secret_vars)

    docs_dir = Path(cfg["paths"]["documents"])
    if not docs_dir.is_absolute():
        docs_dir = root / docs_dir

    chroma_dir = Path(cfg["vector_store"]["persist_directory"])
    if not chroma_dir.is_absolute():
        chroma_dir = root / chroma_dir

    bm25_path = root / "data" / "processed" / "bm25_corpus.json"
    manifest_path = root / "data" / "processed" / "ingestion_manifest.json"

    emb_cfg = cfg["providers"]["embeddings"]
    provider = embedding_provider
    if provider is None:
        api_key = get_api_key(cfg)
        provider = OpenRouterEmbeddingProvider(
            api_key=api_key,
            model=emb_cfg["model"],
            base_url=emb_cfg.get("base_url", "https://openrouter.ai/api/v1"),
            timeout_seconds=float(emb_cfg.get("timeout_seconds", 60)),
        )

    vector_store = ChromaVectorStore(
        persist_directory=chroma_dir,
        collection_name=cfg["vector_store"]["collection_name"],
        distance_metric=cfg["vector_store"].get("distance_metric", "cosine"),
        embedding_model=emb_cfg["model"],
    )
    bm25_store = BM25CorpusStore(bm25_path)

    chunk_cfg = cfg["chunking"]
    tokenizer = TiktokenTokenizer(model_name=chunk_cfg.get("tokenizer_model"))
    max_tokens = int(chunk_cfg.get("max_tokens", 700))
    overlap_tokens = int(chunk_cfg.get("overlap_tokens", 100))
    min_tokens = int(chunk_cfg.get("min_tokens", 50))

    recursive = bool(cfg.get("ingestion", {}).get("recursive", True))
    pdf_paths = discover_pdfs(docs_dir, recursive=recursive)

    existing_hashes = vector_store.get_document_hashes()
    summary = IngestionSummary(discovered_pdfs=len(pdf_paths))

    logger.info("Discovered %d PDF(s) in %s", len(pdf_paths), docs_dir)

    for pdf_path in pdf_paths:
        doc_start = time.perf_counter()
        extracted = extract_pdf(pdf_path, base_dir=docs_dir)

        if extracted.status == "no_extractable_text":
            summary.ignored_no_text += 1
            summary.total_pages += extracted.page_count
            record = DocumentIngestionRecord(
                source_path=extracted.source_path,
                document_id=extracted.document_id,
                file_hash=extracted.file_hash,
                status="ignored_no_text",
                page_count=extracted.page_count,
                duration_seconds=round(time.perf_counter() - doc_start, 3),
                error_message=extracted.error_message,
            )
            summary.documents.append(record)
            logger.warning("Ignored PDF without extractable text: %s", extracted.source_path)
            continue

        if extracted.status == "error":
            summary.failed_pdfs += 1
            record = DocumentIngestionRecord(
                source_path=extracted.source_path,
                document_id=extracted.document_id,
                file_hash=extracted.file_hash,
                status="error",
                duration_seconds=round(time.perf_counter() - doc_start, 3),
                error_message=extracted.error_message,
            )
            summary.documents.append(record)
            logger.error("Failed extracting PDF %s: %s", extracted.source_path, extracted.error_message)
            continue

        summary.total_pages += extracted.page_count

        if not force_reindex and existing_hashes.get(extracted.document_id) == extracted.file_hash:
            summary.skipped_up_to_date += 1
            record = DocumentIngestionRecord(
                source_path=extracted.source_path,
                document_id=extracted.document_id,
                file_hash=extracted.file_hash,
                status="skipped_up_to_date",
                page_count=extracted.page_count,
                extracted_pages=len(extracted.pages),
                duration_seconds=round(time.perf_counter() - doc_start, 3),
            )
            summary.documents.append(record)
            logger.info("Skipped unchanged PDF: %s", extracted.source_path)
            continue

        chunks = chunk_document(
            extracted,
            max_tokens=max_tokens,
            overlap_tokens=overlap_tokens,
            min_tokens=min_tokens,
            tokenizer=tokenizer,
        )

        if not chunks:
            summary.ignored_no_text += 1
            record = DocumentIngestionRecord(
                source_path=extracted.source_path,
                document_id=extracted.document_id,
                file_hash=extracted.file_hash,
                status="ignored_no_chunks",
                page_count=extracted.page_count,
                extracted_pages=len(extracted.pages),
                duration_seconds=round(time.perf_counter() - doc_start, 3),
                error_message="No chunks produced after normalization.",
            )
            summary.documents.append(record)
            continue

        try:
            vectors = provider.embed_texts([chunk.text for chunk in chunks])
            if summary.embedding_dimension is None and vectors:
                summary.embedding_dimension = len(vectors[0])

            # Replace previous chunks for this document_id before upserting new ones.
            vector_store.delete_document(extracted.document_id)
            vector_store.upsert_chunks(chunks, vectors)

            bm25_store.delete_document(extracted.document_id)
            bm25_store.upsert_chunks(chunks)
            bm25_store.save()
        except Exception as exc:
            summary.failed_pdfs += 1
            record = DocumentIngestionRecord(
                source_path=extracted.source_path,
                document_id=extracted.document_id,
                file_hash=extracted.file_hash,
                status="error",
                page_count=extracted.page_count,
                extracted_pages=len(extracted.pages),
                duration_seconds=round(time.perf_counter() - doc_start, 3),
                error_message=str(exc),
            )
            summary.documents.append(record)
            logger.error("Failed indexing PDF %s: %s", extracted.source_path, exc)
            continue

        summary.processed_pdfs += 1
        summary.total_chunks_generated += len(chunks)
        summary.total_embeddings_generated += len(vectors)
        record = DocumentIngestionRecord(
            source_path=extracted.source_path,
            document_id=extracted.document_id,
            file_hash=extracted.file_hash,
            status="indexed",
            page_count=extracted.page_count,
            extracted_pages=len(extracted.pages),
            chunks_count=len(chunks),
            embeddings_count=len(vectors),
            duration_seconds=round(time.perf_counter() - doc_start, 3),
        )
        summary.documents.append(record)
        logger.info(
            "Indexed %s (%d pages, %d chunks)",
            extracted.source_path,
            extracted.page_count,
            len(chunks),
        )

    bm25_store.save()
    summary.chroma_total_chunks = vector_store.count()
    summary.bm25_total_chunks = bm25_store.count()
    summary.duration_seconds = round(time.perf_counter() - start_time, 3)

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", encoding="utf-8") as f:
        json.dump(asdict(summary), f, ensure_ascii=False, indent=2)

    return summary


if __name__ == "__main__":
    result = run_ingestion()
    print(json.dumps(asdict(result), ensure_ascii=False, indent=2))
