"""BM25 lexical retriever using the synchronized corpus from Stage 2."""

import json
from pathlib import Path
from typing import Any

from rank_bm25 import BM25Okapi

from deviabot.core.exceptions import RetrievalError
from deviabot.core.models import DocumentChunk, RetrievedChunk
from deviabot.ingestion.bm25_store import tokenize_lexical


class BM25Retriever:
    """Lexical retriever backed by rank-bm25."""

    def __init__(self, corpus_path: Path | str) -> None:
        self.corpus_path = Path(corpus_path)
        if not self.corpus_path.exists():
            raise RetrievalError(f"BM25 corpus file not found: {self.corpus_path}")

        with self.corpus_path.open("r", encoding="utf-8") as f:
            data = json.load(f)

        raw_chunks = data.get("chunks", []) if isinstance(data, dict) else []
        if not raw_chunks:
            raise RetrievalError(f"BM25 corpus is empty: {self.corpus_path}")

        self._chunks: list[DocumentChunk] = []
        tokenized_corpus: list[list[str]] = []
        for item in raw_chunks:
            chunk = DocumentChunk(
                chunk_id=item["chunk_id"],
                document_id=item["document_id"],
                source_path=item["source_path"],
                page_number=item.get("page_number"),
                text=item["text"],
                metadata=dict(item.get("metadata") or {}),
            )
            self._chunks.append(chunk)
            tokens = item.get("lexical_tokens") or tokenize_lexical(chunk.text)
            tokenized_corpus.append(tokens)

        self._bm25 = BM25Okapi(tokenized_corpus)

    def retrieve(self, query: str, top_k: int = 20) -> list[RetrievedChunk]:
        """Retrieve top_k chunks by BM25 score with 1-based ranks."""
        if not query or not query.strip():
            return []

        query_tokens = tokenize_lexical(query)
        if not query_tokens:
            return []

        scores = self._bm25.get_scores(query_tokens)
        scored_indices = [
            (idx, float(score))
            for idx, score in enumerate(scores)
            if float(score) > 0.0
        ]
        scored_indices.sort(
            key=lambda pair: (-pair[1], self._chunks[pair[0]].chunk_id)
        )

        results: list[RetrievedChunk] = []
        for rank, (idx, score) in enumerate(scored_indices[:top_k], start=1):
            results.append(
                RetrievedChunk(
                    chunk=self._chunks[idx],
                    score=score,
                    rank=rank,
                    strategy="bm25",
                )
            )
        return results
