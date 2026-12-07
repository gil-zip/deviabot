"""Context assembly with token budget enforcement and source traceability."""

from dataclasses import dataclass, field
from typing import Any

from deviabot.ingestion.chunker import TiktokenTokenizer, Tokenizer
from deviabot.retrieval.hybrid_retriever import FusedResult


@dataclass(frozen=True)
class AssembledContext:
    """Formatted context string and exact sources included within token budget."""

    context_text: str
    used_results: list[FusedResult] = field(default_factory=list)
    sources: list[dict[str, Any]] = field(default_factory=list)
    total_tokens: int = 0


def build_context(
    results: list[FusedResult],
    context_max_tokens: int = 6000,
    tokenizer: Tokenizer | None = None,
) -> AssembledContext:
    """Assemble ranked chunks into a formatted context respecting token budget."""
    if not results:
        return AssembledContext(context_text="")

    tok = tokenizer or TiktokenTokenizer()
    blocks: list[str] = []
    used: list[FusedResult] = []
    sources: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    running_tokens = 0

    for item in results:
        chunk = item.retrieved.chunk
        if chunk.chunk_id in seen_ids:
            continue
        seen_ids.add(chunk.chunk_id)

        meta = chunk.metadata
        filename = meta.get("filename") or chunk.source_path
        page_start = meta.get("page_start") or chunk.page_number
        page_end = meta.get("page_end") or page_start
        page_label = (
            f"{page_start}"
            if page_end is None or page_end == page_start
            else f"{page_start}-{page_end}"
        )

        source_idx = len(used) + 1
        block = (
            f"[FONTE {source_idx}]\n"
            f"Documento: {filename}\n"
            f"Página: {page_label}\n"
            f"Chunk: {chunk.chunk_id}\n"
            f"Conteúdo:\n{chunk.text}"
        )

        block_tokens = tok.count_tokens(block)
        if used and running_tokens + block_tokens > context_max_tokens:
            break
        if not used and block_tokens > context_max_tokens:
            # First chunk alone exceeds budget: include it rather than returning empty.
            pass

        blocks.append(block)
        used.append(item)
        running_tokens += block_tokens
        sources.append(
            {
                "source_index": source_idx,
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "filename": filename,
                "source_path": chunk.source_path,
                "page_start": page_start,
                "page_end": page_end,
                "rrf_score": round(item.rrf_score, 6),
                "bm25_rank": item.bm25_rank,
                "vector_rank": item.vector_rank,
            }
        )

    context_text = "\n\n".join(blocks)
    return AssembledContext(
        context_text=context_text,
        used_results=used,
        sources=sources,
        total_tokens=tok.count_tokens(context_text) if context_text else 0,
    )
