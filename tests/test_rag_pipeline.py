"""Unit and offline integration tests for Stage 3 hybrid retrieval and generation."""

from pathlib import Path
from types import SimpleNamespace

import pymupdf
import pytest

from deviabot.core.config import load_settings
from deviabot.core.models import DocumentChunk, GenerationResponse, RetrievedChunk
from deviabot.generation.context_builder import build_context
from deviabot.generation.openrouter_llm import OpenRouterLLMProvider
from deviabot.generation.prompts import ABSTENTION_MESSAGE
from deviabot.generation.providers import EmbeddingProvider, LLMProvider
from deviabot.generation.rag_pipeline import build_rag_pipeline_from_settings
from deviabot.ingestion.pipeline import run_ingestion
from deviabot.retrieval.hybrid_retriever import (
    FusedResult,
    HybridRetriever,
    reciprocal_rank_fusion,
)


class MockEmbeddingProvider(EmbeddingProvider):
    """Deterministic offline embedding provider."""

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for text in texts:
            lower = text.lower()
            v0 = 1.0 if "bm25" in lower or "rrf" in lower else 0.1
            v1 = 1.0 if "chromadb" in lower or "vetorial" in lower else 0.1
            v2 = 1.0 if "seguranca" in lower or "owasp" in lower else 0.1
            vectors.append([v0, v1, v2, 0.5])
        return vectors


class MockLLMProvider(LLMProvider):
    """Deterministic offline LLM provider."""

    def __init__(self) -> None:
        self.calls: list[list[dict[str, str]]] = []
        self.model = "mock-llm"

    def generate(self, messages, temperature=None, max_tokens=None, **kwargs):
        self.calls.append(messages)
        return GenerationResponse(
            content="Conforme [FONTE 1], a recuperação híbrida combina BM25 e ChromaDB via RRF.",
            model=self.model,
            provider="mock",
            usage={"prompt_tokens": 50, "completion_tokens": 20, "total_tokens": 70},
            latency_ms=12.5,
        )


def _create_pdf(path: Path, pages_text: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open()
    for text in pages_text:
        page = doc.new_page()
        page.insert_textbox(pymupdf.Rect(50, 50, 545, 790), text)
    doc.save(path)
    doc.close()


def test_reciprocal_rank_fusion_scoring_and_tiebreak():
    c1 = DocumentChunk("c1", "d1", "a.pdf", 1, "texto 1")
    c2 = DocumentChunk("c2", "d1", "a.pdf", 2, "texto 2")
    c3 = DocumentChunk("c3", "d2", "b.pdf", 1, "texto 3")

    bm25 = [
        RetrievedChunk(c1, score=5.0, rank=1, strategy="bm25"),
        RetrievedChunk(c2, score=3.0, rank=2, strategy="bm25"),
    ]
    vec = [
        RetrievedChunk(c2, score=0.9, rank=1, strategy="vector"),
        RetrievedChunk(c3, score=0.7, rank=2, strategy="vector"),
    ]

    fused = reciprocal_rank_fusion(bm25, vec, k=60, top_k=3)
    assert [f.retrieved.chunk.chunk_id for f in fused] == ["c2", "c1", "c3"]
    assert fused[0].bm25_rank == 2
    assert fused[0].vector_rank == 1
    assert fused[0].rrf_score == pytest.approx((1 / 62) + (1 / 61))
    assert fused[1].bm25_rank == 1
    assert fused[1].vector_rank is None


def test_hybrid_output_preserves_all_pre_fusion_candidates():
    class CandidateRetriever:
        def __init__(self, candidates):
            self.candidates = candidates

        def retrieve(self, query, top_k):
            return self.candidates[:top_k]

    chunk_a = DocumentChunk("a", "doc-a", "a.pdf", 1, "a")
    chunk_b = DocumentChunk("b", "doc-b", "b.pdf", 2, "b")
    chunk_c = DocumentChunk("c", "doc-c", "c.pdf", 3, "c")
    bm25_candidates = [
        RetrievedChunk(chunk_a, 8.0, 1, "bm25"),
        RetrievedChunk(chunk_b, 4.0, 2, "bm25"),
    ]
    vector_candidates = [
        RetrievedChunk(chunk_b, 0.9, 1, "vector"),
        RetrievedChunk(chunk_c, 0.7, 2, "vector"),
    ]
    retriever = HybridRetriever(
        CandidateRetriever(bm25_candidates),
        CandidateRetriever(vector_candidates),
        bm25_candidate_k=2,
        vector_candidate_k=2,
        rrf_k=60,
        top_k=1,
    )

    result = retriever.retrieve("query", strategy="hybrid")

    assert [item.chunk.chunk_id for item in result.bm25_results] == ["a", "b"]
    assert [item.chunk.chunk_id for item in result.vector_results] == ["b", "c"]
    assert [item.retrieved.chunk.chunk_id for item in result.results] == ["b"]


def test_context_builder_respects_token_budget():
    c1 = DocumentChunk("c1", "d1", "a.pdf", 1, "palavra " * 40, {"filename": "a.pdf", "page_start": 1})
    c2 = DocumentChunk("c2", "d1", "a.pdf", 2, "palavra " * 40, {"filename": "a.pdf", "page_start": 2})

    results = [
        FusedResult(RetrievedChunk(c1, 0.03, 1, "hybrid"), rrf_score=0.03, bm25_rank=1),
        FusedResult(RetrievedChunk(c2, 0.02, 2, "hybrid"), rrf_score=0.02, vector_rank=1),
    ]
    assembled = build_context(results, context_max_tokens=90)
    assert len(assembled.used_results) == 1
    assert len(assembled.sources) == 1
    assert assembled.sources[0]["chunk_id"] == "c1"
    assert "[FONTE 1]" in assembled.context_text


def test_openrouter_llm_provider_mock_client():
    class FakeClient:
        def __init__(self) -> None:
            self.chat = SimpleNamespace(completions=self)

        def create(self, **kwargs):
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content="Resposta mockada."))],
                usage=SimpleNamespace(prompt_tokens=10, completion_tokens=5, total_tokens=15),
            )

    llm = OpenRouterLLMProvider(
        api_key="mock-key",
        model="google/gemini-2.5-flash-lite",
        client=FakeClient(),
    )
    res = llm.generate([{"role": "user", "content": "Olá"}])
    assert res.content == "Resposta mockada."
    assert res.usage["total_tokens"] == 15


def test_rag_pipeline_strategies_citations_and_abstention(tmp_path: Path):
    docs_dir = tmp_path / "data" / "documents"
    _create_pdf(docs_dir / "rag.pdf", ["A recuperacao hibrida usa BM25 e ChromaDB com fusao RRF."])
    _create_pdf(docs_dir / "sec.pdf", ["OWASP Top 10 aborda seguranca em aplicacoes com LLM."])
    _create_pdf(docs_dir / "eng.pdf", ["Engenharia de software exige testes unitarios e modularidade."])
    _create_pdf(docs_dir / "eth.pdf", ["Etica e governanca em IA requerem transparencia e auditoria."])

    settings = load_settings()
    settings["paths"]["documents"] = "data/documents"
    settings["vector_store"]["persist_directory"] = "data/chroma"
    settings["logging"]["log_to_file"] = False

    mock_emb = MockEmbeddingProvider()
    run_ingestion(settings=settings, embedding_provider=mock_emb, root_dir=tmp_path)

    mock_llm = MockLLMProvider()
    pipeline = build_rag_pipeline_from_settings(
        settings=settings,
        root_dir=tmp_path,
        embedding_provider=mock_emb,
        llm_provider=mock_llm,
    )

    for strat in ("bm25", "vector", "hybrid"):
        res = pipeline.query("Como funciona BM25 com RRF?", strategy=strat)
        assert res.strategy == strat
        assert res.abstained is False
        assert len(res.sources) >= 1
        assert len(res.retrieved_contexts) >= 1
        assert len(res.retrieval_rankings) >= 1
        assert res.retrieval_rankings[0]["chunk_id"] == res.sources[0]["chunk_id"]
        assert res.retrieval_rankings[0]["used_in_context"] is True
        assert res.retrieval_latency_ms >= 0.0
        assert res.generation_latency_ms >= 0.0

    # Abstention when BM25 finds no lexical match (and we force bm25 strategy)
    abstain_res = pipeline.query("zzzz_termo_inexistente_xyz", strategy="bm25")
    assert abstain_res.abstained is True
    assert abstain_res.answer == ABSTENTION_MESSAGE
    assert abstain_res.sources == []
    assert abstain_res.retrieved_contexts == []
