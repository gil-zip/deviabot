"""Vector retriever backed by ChromaDB and an EmbeddingProvider."""

from pathlib import Path

import chromadb

from deviabot.core.exceptions import RetrievalError
from deviabot.core.models import DocumentChunk, RetrievedChunk
from deviabot.generation.providers import EmbeddingProvider


class VectorRetriever:
    """Semantic retriever using ChromaDB persistent collection."""

    def __init__(
        self,
        persist_directory: Path | str,
        collection_name: str,
        embedding_provider: EmbeddingProvider,
    ) -> None:
        self.persist_directory = Path(persist_directory)
        if not self.persist_directory.exists():
            raise RetrievalError(
                f"ChromaDB directory not found: {self.persist_directory}"
            )

        self._embedding_provider = embedding_provider
        self._client = chromadb.PersistentClient(path=str(self.persist_directory))
        try:
            self._collection = self._client.get_collection(name=collection_name)
        except Exception as exc:
            raise RetrievalError(
                f"ChromaDB collection '{collection_name}' not found: {exc}"
            ) from exc

    def retrieve(self, query: str, top_k: int = 20) -> list[RetrievedChunk]:
        """Retrieve top_k chunks by vector similarity with 1-based ranks."""
        if not query or not query.strip():
            return []

        total = self._collection.count()
        if total == 0:
            return []

        query_vector = self._embedding_provider.embed_query(query)
        if not query_vector:
            raise RetrievalError("Embedding provider returned an empty query vector.")

        n_results = min(top_k, total)
        raw = self._collection.query(
            query_embeddings=[query_vector],
            n_results=n_results,
            include=["documents", "metadatas", "distances"],
        )

        ids = (raw.get("ids") or [[]])[0]
        docs = (raw.get("documents") or [[]])[0]
        metas = (raw.get("metadatas") or [[]])[0]
        dists = (raw.get("distances") or [[]])[0]

        results: list[RetrievedChunk] = []
        for rank, (chunk_id, text, meta, dist) in enumerate(
            zip(ids, docs, metas, dists), start=1
        ):
            metadata = dict(meta or {})
            similarity = 1.0 - float(dist)
            chunk = DocumentChunk(
                chunk_id=str(chunk_id),
                document_id=str(metadata.get("document_id", "")),
                source_path=str(metadata.get("source_path", "")),
                page_number=metadata.get("page_start"),
                text=str(text or ""),
                metadata=metadata,
            )
            results.append(
                RetrievedChunk(
                    chunk=chunk,
                    score=similarity,
                    rank=rank,
                    strategy="vector",
                )
            )
        return results
