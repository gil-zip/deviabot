"""End-to-end RAG query pipeline with traceability and abstention."""

from dataclasses import dataclass, field
from pathlib import Path
import time
from typing import Any

from deviabot.core.config import get_api_key, get_project_root, load_settings
from deviabot.core.logging import setup_logging
from deviabot.generation.context_builder import build_context
from deviabot.generation.openrouter_embeddings import OpenRouterEmbeddingProvider
from deviabot.generation.openrouter_llm import OpenRouterLLMProvider
from deviabot.generation.prompts import ABSTENTION_MESSAGE, build_rag_messages
from deviabot.generation.providers import EmbeddingProvider, LLMProvider
from deviabot.retrieval.bm25_retriever import BM25Retriever
from deviabot.retrieval.hybrid_retriever import HybridRetriever
from deviabot.retrieval.vector_retriever import VectorRetriever


@dataclass(frozen=True)
class RAGResult:
    """Complete traceable result of a RAG query."""

    question: str
    answer: str
    strategy: str
    abstained: bool
    sources: list[dict[str, Any]] = field(default_factory=list)
    context_tokens: int = 0
    retrieval_latency_ms: float = 0.0
    generation_latency_ms: float = 0.0
    total_latency_ms: float = 0.0
    model: str = ""
    usage: dict[str, int] = field(default_factory=dict)
    retrieved_contexts: list[str] = field(default_factory=list)
    retrieval_rankings: list[dict[str, Any]] = field(default_factory=list)
    bm25_rankings: list[dict[str, Any]] = field(default_factory=list)
    vector_rankings: list[dict[str, Any]] = field(default_factory=list)
    hybrid_rankings: list[dict[str, Any]] = field(default_factory=list)


class RAGPipeline:
    """Coordinates retrieval, context assembly, abstention, and generation."""

    def __init__(
        self,
        retriever: HybridRetriever,
        llm_provider: LLMProvider,
        default_strategy: str = "hybrid",
        context_max_tokens: int = 6000,
        abstain_without_evidence: bool = True,
        include_sources: bool = True,
        temperature: float = 0.2,
        max_tokens: int = 2000,
    ) -> None:
        self.retriever = retriever
        self.llm_provider = llm_provider
        self.default_strategy = default_strategy
        self.context_max_tokens = context_max_tokens
        self.abstain_without_evidence = abstain_without_evidence
        self.include_sources = include_sources
        self.temperature = temperature
        self.max_tokens = max_tokens

    def query(
        self,
        question: str,
        strategy: str | None = None,
    ) -> RAGResult:
        """Execute retrieval and grounded generation for a user question."""
        total_start = time.perf_counter()
        active_strategy = strategy or self.default_strategy

        retrieval_out = self.retriever.retrieve(question, strategy=active_strategy)
        assembled = build_context(
            retrieval_out.results,
            context_max_tokens=self.context_max_tokens,
        )

        if not assembled.used_results and self.abstain_without_evidence:
            return RAGResult(
                question=question,
                answer=ABSTENTION_MESSAGE,
                strategy=retrieval_out.strategy,
                abstained=True,
                sources=[],
                context_tokens=0,
                retrieval_latency_ms=retrieval_out.latency_ms,
                generation_latency_ms=0.0,
                total_latency_ms=round((time.perf_counter() - total_start) * 1000, 2),
                model=getattr(self.llm_provider, "model", ""),
                retrieval_rankings=_serialize_rankings(retrieval_out, set()),
                bm25_rankings=_serialize_candidates(
                    retrieval_out.bm25_results, "bm25", set()
                ),
                vector_rankings=_serialize_candidates(
                    retrieval_out.vector_results, "vector", set()
                ),
                hybrid_rankings=(
                    _serialize_rankings(retrieval_out, set())
                    if retrieval_out.strategy == "hybrid"
                    else []
                ),
            )

        messages = build_rag_messages(question, assembled.context_text)
        gen_response = self.llm_provider.generate(
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )

        used_chunk_ids = {item.retrieved.chunk.chunk_id for item in assembled.used_results}
        return RAGResult(
            question=question,
            answer=gen_response.content,
            strategy=retrieval_out.strategy,
            abstained=False,
            sources=assembled.sources if self.include_sources else [],
            context_tokens=assembled.total_tokens,
            retrieval_latency_ms=retrieval_out.latency_ms,
            generation_latency_ms=gen_response.latency_ms,
            total_latency_ms=round((time.perf_counter() - total_start) * 1000, 2),
            model=gen_response.model,
            usage=gen_response.usage,
            retrieved_contexts=[item.retrieved.chunk.text for item in assembled.used_results],
            retrieval_rankings=_serialize_rankings(
                retrieval_out,
                used_chunk_ids,
            ),
            bm25_rankings=_serialize_candidates(
                retrieval_out.bm25_results, "bm25", used_chunk_ids
            ),
            vector_rankings=_serialize_candidates(
                retrieval_out.vector_results, "vector", used_chunk_ids
            ),
            hybrid_rankings=(
                _serialize_rankings(retrieval_out, used_chunk_ids)
                if retrieval_out.strategy == "hybrid"
                else []
            ),
        )


def _serialize_rankings(retrieval_out, used_chunk_ids: set[str]) -> list[dict[str, Any]]:
    """Serialize retrieval evidence without changing the public answer behavior."""
    return [
        _chunk_ranking_record(
            item.retrieved.chunk,
            {
                "chunk_id": item.retrieved.chunk.chunk_id,
                "strategy": retrieval_out.strategy,
                "final_rank": item.retrieved.rank,
                "score": item.retrieved.score,
                "bm25_rank": item.bm25_rank,
                "vector_rank": item.vector_rank,
                "rrf_score": item.rrf_score if retrieval_out.strategy == "hybrid" else None,
                "used_in_context": item.retrieved.chunk.chunk_id in used_chunk_ids,
            },
        )
        for item in retrieval_out.results
    ]


def _serialize_candidates(candidates, strategy: str, used_chunk_ids: set[str]):
    """Capture a lexical or vector candidate list before any RRF truncation."""
    return [
        _chunk_ranking_record(
            item.chunk,
            {
                "strategy": strategy,
                "rank": item.rank,
                "score": item.score,
                "used_in_context": item.chunk.chunk_id in used_chunk_ids,
            },
        )
        for item in candidates
    ]


def _chunk_ranking_record(chunk, ranking: dict[str, Any]) -> dict[str, Any]:
    metadata = chunk.metadata or {}
    source_path = str(metadata.get("source_path") or chunk.source_path)
    return {
        **ranking,
        "chunk_id": chunk.chunk_id,
        "document_id": chunk.document_id,
        "document": source_path,
        "filename": metadata.get("filename") or Path(source_path).name,
        "page_start": metadata.get("page_start", chunk.page_number),
        "page_end": metadata.get("page_end", chunk.page_number),
    }


def build_rag_pipeline_from_settings(
    settings: dict[str, Any] | None = None,
    root_dir: Path | None = None,
    embedding_provider: EmbeddingProvider | None = None,
    llm_provider: LLMProvider | None = None,
) -> RAGPipeline:
    """Factory that builds a RAGPipeline from config/settings.yaml."""
    cfg = settings or load_settings()
    root = root_dir or get_project_root()

    secret_vars = list(cfg.get("environment_variables", {}).values())
    setup_logging(cfg.get("logging"), logger_name="deviabot.rag", secret_env_vars=secret_vars)

    api_key = None
    if embedding_provider is None or llm_provider is None:
        api_key = get_api_key(cfg)

    emb_cfg = cfg["providers"]["embeddings"]
    emb = embedding_provider or OpenRouterEmbeddingProvider(
        api_key=api_key or "",
        model=emb_cfg["model"],
        base_url=emb_cfg.get("base_url", "https://openrouter.ai/api/v1"),
        timeout_seconds=float(emb_cfg.get("timeout_seconds", 60)),
    )

    llm_cfg = cfg["providers"]["llm"]
    llm = llm_provider or OpenRouterLLMProvider(
        api_key=api_key or "",
        model=llm_cfg["model"],
        base_url=llm_cfg.get("base_url", "https://openrouter.ai/api/v1"),
        default_temperature=float(llm_cfg.get("temperature", 0.2)),
        default_max_tokens=int(llm_cfg.get("max_tokens", 2000)),
        timeout_seconds=float(llm_cfg.get("timeout_seconds", 60)),
    )

    bm25_path = root / "data" / "processed" / "bm25_corpus.json"
    chroma_dir = Path(cfg["vector_store"]["persist_directory"])
    if not chroma_dir.is_absolute():
        chroma_dir = root / chroma_dir

    bm25_ret = BM25Retriever(bm25_path)
    vec_ret = VectorRetriever(
        persist_directory=chroma_dir,
        collection_name=cfg["vector_store"]["collection_name"],
        embedding_provider=emb,
    )

    ret_cfg = cfg["retrieval"]
    hybrid_ret = HybridRetriever(
        bm25_retriever=bm25_ret,
        vector_retriever=vec_ret,
        bm25_candidate_k=int(ret_cfg["bm25"]["candidate_k"]),
        vector_candidate_k=int(ret_cfg["vector"]["candidate_k"]),
        rrf_k=int(ret_cfg["rrf"]["k"]),
        top_k=int(ret_cfg["top_k"]),
    )

    gen_cfg = cfg["generation"]
    return RAGPipeline(
        retriever=hybrid_ret,
        llm_provider=llm,
        default_strategy=ret_cfg.get("default_strategy", "hybrid"),
        context_max_tokens=int(gen_cfg.get("context_max_tokens", 6000)),
        abstain_without_evidence=bool(gen_cfg.get("abstain_without_evidence", True)),
        include_sources=bool(gen_cfg.get("include_sources", True)),
        temperature=float(gen_cfg.get("temperature", 0.2)),
        max_tokens=int(gen_cfg.get("max_tokens", 2000)),
    )
