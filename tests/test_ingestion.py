"""Unit tests for Stage 2 PDF ingestion and indexing pipeline."""

from pathlib import Path
from types import SimpleNamespace

import pymupdf
import pytest

from deviabot.core.config import load_settings
from deviabot.core.exceptions import ProviderError
from deviabot.generation.openrouter_embeddings import OpenRouterEmbeddingProvider
from deviabot.generation.providers import EmbeddingProvider
from deviabot.ingestion.chunker import TiktokenTokenizer, chunk_document
from deviabot.ingestion.pdf_extractor import discover_pdfs, extract_pdf, normalize_text
from deviabot.ingestion.pipeline import run_ingestion


class MockEmbeddingProvider(EmbeddingProvider):
    """Deterministic mock embedding provider for offline unit tests."""

    def __init__(self, dim: int = 8) -> None:
        self.dim = dim
        self.calls: list[list[str]] = []

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        self.calls.append(list(texts))
        return [[float((idx + 1) % 5) / 10.0] * self.dim for idx, _ in enumerate(texts)]


def _create_pdf(path: Path, pages_text: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open()
    for text in pages_text:
        page = doc.new_page()
        if text:
            page.insert_textbox(pymupdf.Rect(50, 50, 545, 790), text)
    doc.save(path)
    doc.close()


def test_normalize_text_preserves_meaning():
    raw = "Desenvol-\nvimento   de   software\x00\n\n\ncom   IA."
    assert normalize_text(raw) == "Desenvolvimento de software\n\ncom IA."


def test_extract_pdf_valid_and_no_text(tmp_path: Path):
    docs_dir = tmp_path / "data" / "documents"
    valid_pdf = docs_dir / "valid.pdf"
    blank_pdf = docs_dir / "blank.pdf"

    _create_pdf(valid_pdf, ["Pagina um sobre RAG e BM25.", "Pagina dois sobre ChromaDB."])
    _create_pdf(blank_pdf, ["", ""])

    extracted_valid = extract_pdf(valid_pdf, base_dir=docs_dir)
    assert extracted_valid.status == "extracted"
    assert extracted_valid.page_count == 2
    assert len(extracted_valid.pages) == 2
    assert extracted_valid.pages[0].page_number == 1
    assert extracted_valid.pages[1].page_number == 2

    extracted_blank = extract_pdf(blank_pdf, base_dir=docs_dir)
    assert extracted_blank.status == "no_extractable_text"
    assert extracted_blank.pages == []


def test_extract_pdf_corrupted(tmp_path: Path):
    docs_dir = tmp_path / "data" / "documents"
    docs_dir.mkdir(parents=True)
    bad_pdf = docs_dir / "corrupted.pdf"
    bad_pdf.write_bytes(b"not a valid pdf")

    extracted = extract_pdf(bad_pdf, base_dir=docs_dir)
    assert extracted.status == "error"
    assert extracted.error_message


def test_chunk_document_limits_and_metadata(tmp_path: Path):
    docs_dir = tmp_path / "data" / "documents"
    pdf_path = docs_dir / "long.pdf"
    para = " ".join(["palavra"] * 120)
    _create_pdf(pdf_path, [f"{para}\n\n{para}", f"{para}\n\n{para}"])

    extracted = extract_pdf(pdf_path, base_dir=docs_dir)
    tok = TiktokenTokenizer()
    chunks = chunk_document(
        extracted,
        max_tokens=200,
        overlap_tokens=40,
        min_tokens=20,
        tokenizer=tok,
    )

    assert len(chunks) >= 2
    for idx, chunk in enumerate(chunks):
        assert chunk.chunk_id == f"{extracted.document_id}::chunk_{idx:04d}"
        assert chunk.metadata["token_count"] <= 220
        assert chunk.metadata["page_start"] >= 1
        assert chunk.metadata["page_end"] >= chunk.metadata["page_start"]
        assert chunk.metadata["file_hash"] == extracted.file_hash


def test_openrouter_embeddings_dimension_validation():
    class FakeClient:
        def __init__(self, vectors):
            self._vectors = vectors
            self.embeddings = self

        def create(self, model, input):
            data = [
                SimpleNamespace(index=i, embedding=self._vectors[i])
                for i in range(len(input))
            ]
            return SimpleNamespace(data=data)

    provider = OpenRouterEmbeddingProvider(
        api_key="mock-key",
        model="qwen/qwen3-embedding-8b",
        client=FakeClient([[0.1, 0.2, 0.3], [0.4, 0.5]]),
    )
    with pytest.raises(ProviderError, match="Inconsistent embedding dimension"):
        provider.embed_texts(["a", "b"])


def test_pipeline_idempotency_and_separation(tmp_path: Path):
    docs_dir = tmp_path / "data" / "documents"
    eval_dir = tmp_path / "data" / "evaluation"
    eval_dir.mkdir(parents=True)
    (eval_dir / "evaluation_dataset.json").write_text("{}", encoding="utf-8")

    pdf_a = docs_dir / "sub" / "doc_a.pdf"
    pdf_empty = docs_dir / "empty.pdf"
    _create_pdf(pdf_a, ["Conteudo tecnico sobre recuperacao hibrida com BM25 e RRF."])
    _create_pdf(pdf_empty, [""])

    settings = load_settings()
    settings["paths"]["documents"] = "data/documents"
    settings["vector_store"]["persist_directory"] = "data/chroma"
    settings["logging"]["log_to_file"] = False

    mock_emb = MockEmbeddingProvider(dim=8)

    # First run: indexes doc_a, ignores empty.pdf, ignores evaluation_dataset.json.
    summary_1 = run_ingestion(
        settings=settings,
        embedding_provider=mock_emb,
        root_dir=tmp_path,
    )
    assert summary_1.discovered_pdfs == 2
    assert summary_1.processed_pdfs == 1
    assert summary_1.ignored_no_text == 1
    assert summary_1.chroma_total_chunks == summary_1.bm25_total_chunks
    assert summary_1.chroma_total_chunks >= 1
    assert len(mock_emb.calls) == 1

    # Second run without changes: idempotent, zero new embedding calls.
    summary_2 = run_ingestion(
        settings=settings,
        embedding_provider=mock_emb,
        root_dir=tmp_path,
    )
    assert summary_2.processed_pdfs == 0
    assert summary_2.skipped_up_to_date == 1
    assert summary_2.chroma_total_chunks == summary_1.chroma_total_chunks
    assert len(mock_emb.calls) == 1

    # Modify doc_a: reindexes without duplicating chunks.
    _create_pdf(pdf_a, ["Conteudo atualizado sobre RAG e avaliacao com RAGAS."])
    summary_3 = run_ingestion(
        settings=settings,
        embedding_provider=mock_emb,
        root_dir=tmp_path,
    )
    assert summary_3.processed_pdfs == 1
    assert summary_3.chroma_total_chunks == summary_3.bm25_total_chunks
    assert len(mock_emb.calls) == 2
