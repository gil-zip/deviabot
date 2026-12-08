"""Hybrid retrieval combining BM25 and Vector search via Reciprocal Rank Fusion."""

from dataclasses import dataclass, field
import time

from deviabot.core.exceptions import RetrievalError
from deviabot.core.models import RetrievedChunk
from deviabot.retrieval.bm25_retriever import BM25Retriever
from deviabot.retrieval.vector_retriever import VectorRetriever


@dataclass(frozen=True)
class FusedResult:
    """Retrieved chunk enriched with individual strategy ranks and RRF score."""

    retrieved: RetrievedChunk
    rrf_score: float
    bm25_rank: int | None = None
    vector_rank: int | None = None


@dataclass(frozen=True)
class RetrievalOutput:
    """Complete retrieval output with traceability and timing."""

    strategy: str
    results: list[FusedResult] = field(default_factory=list)
    bm25_candidates: int = 0
    vector_candidates: int = 0
    latency_ms: float = 0.0
    bm25_results: list[RetrievedChunk] = field(default_factory=list)
    vector_results: list[RetrievedChunk] = field(default_factory=list)


def reciprocal_rank_fusion(
    bm25_results: list[RetrievedChunk],
    vector_results: list[RetrievedChunk],
    k: int = 60,
    top_k: int = 5,
) -> list[FusedResult]:
    """Fuse BM25 and Vector rankings using RRF(d) = sum(1 / (k + rank_r(d)))."""
    scores: dict[str, float] = {}
    chunks_by_id: dict[str, RetrievedChunk] = {}
    bm25_ranks: dict[str, int] = {}
    vector_ranks: dict[str, int] = {}

    for item in bm25_results:
        cid = item.chunk.chunk_id
        scores[cid] = scores.get(cid, 0.0) + (1.0 / (k + item.rank))
        chunks_by_id.setdefault(cid, item)
        bm25_ranks[cid] = item.rank

    for item in vector_results:
        cid = item.chunk.chunk_id
        scores[cid] = scores.get(cid, 0.0) + (1.0 / (k + item.rank))
        chunks_by_id.setdefault(cid, item)
        vector_ranks[cid] = item.rank

    ordered_ids = sorted(scores.keys(), key=lambda cid: (-scores[cid], cid))

    fused: list[FusedResult] = []
    for final_rank, cid in enumerate(ordered_ids[:top_k], start=1):
        base = chunks_by_id[cid]
        rrf_score = scores[cid]
        fused.append(
            FusedResult(
                retrieved=RetrievedChunk(
                    chunk=base.chunk,
                    score=rrf_score,
                    rank=final_rank,
                    strategy="hybrid",
                ),
                rrf_score=rrf_score,
                bm25_rank=bm25_ranks.get(cid),
                vector_rank=vector_ranks.get(cid),
            )
        )
    return fused


class HybridRetriever:
    """Unified retriever supporting 'bm25', 'vector', and 'hybrid' strategies."""

    def __init__(
        self,
        bm25_retriever: BM25Retriever | None = None,
        vector_retriever: VectorRetriever | None = None,
        bm25_candidate_k: int = 20,
        vector_candidate_k: int = 20,
        rrf_k: int = 60,
        top_k: int = 5,
    ) -> None:
        self.bm25_retriever = bm25_retriever
        self.vector_retriever = vector_retriever
        self.bm25_candidate_k = bm25_candidate_k
        self.vector_candidate_k = vector_candidate_k
        self.rrf_k = rrf_k
        self.top_k = top_k

    def retrieve(self, query: str, strategy: str = "hybrid") -> RetrievalOutput:
        """Execute retrieval using the requested strategy."""
        start = time.perf_counter()
        normalized = strategy.lower().strip()

        if normalized == "bm25":
            if not self.bm25_retriever:
                raise RetrievalError("BM25Retriever is not configured.")
            bm25_res = self.bm25_retriever.retrieve(query, top_k=self.top_k)
            results = [
                FusedResult(retrieved=item, rrf_score=item.score, bm25_rank=item.rank)
                for item in bm25_res
            ]
            return RetrievalOutput(
                strategy="bm25",
                results=results,
                bm25_candidates=len(bm25_res),
                latency_ms=round((time.perf_counter() - start) * 1000, 2),
                bm25_results=bm25_res,
            )

        if normalized == "vector":
            if not self.vector_retriever:
                raise RetrievalError("VectorRetriever is not configured.")
            vec_res = self.vector_retriever.retrieve(query, top_k=self.top_k)
            results = [
                FusedResult(retrieved=item, rrf_score=item.score, vector_rank=item.rank)
                for item in vec_res
            ]
            return RetrievalOutput(
                strategy="vector",
                results=results,
                vector_candidates=len(vec_res),
                latency_ms=round((time.perf_counter() - start) * 1000, 2),
                vector_results=vec_res,
            )

        if normalized == "hybrid":
            if not self.bm25_retriever or not self.vector_retriever:
                raise RetrievalError("Both BM25Retriever and VectorRetriever are required for hybrid.")
            bm25_res = self.bm25_retriever.retrieve(query, top_k=self.bm25_candidate_k)
            vec_res = self.vector_retriever.retrieve(query, top_k=self.vector_candidate_k)
            fused = reciprocal_rank_fusion(
                bm25_res, vec_res, k=self.rrf_k, top_k=self.top_k
            )
            return RetrievalOutput(
                strategy="hybrid",
                results=fused,
                bm25_candidates=len(bm25_res),
                vector_candidates=len(vec_res),
                latency_ms=round((time.perf_counter() - start) * 1000, 2),
                bm25_results=bm25_res,
                vector_results=vec_res,
            )

        raise RetrievalError(f"Unsupported retrieval strategy: '{strategy}'.")
