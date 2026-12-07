"""ChromaDB persistent vector store management for document ingestion."""

from pathlib import Path
from typing import Any

import chromadb

from deviabot.core.exceptions import IngestionError
from deviabot.core.models import DocumentChunk


class ChromaVectorStore:
    """Wrapper around ChromaDB persistent collection with metadata validation."""

    def __init__(
        self,
        persist_directory: Path | str,
        collection_name: str,
        distance_metric: str = "cosine",
        embedding_model: str = "",
    ) -> None:
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name
        self.distance_metric = distance_metric
        self.embedding_model = embedding_model

        self._client = chromadb.PersistentClient(path=str(self.persist_directory))
        collection_meta: dict[str, Any] = {"hnsw:space": distance_metric}
        if embedding_model:
            collection_meta["embedding_model"] = embedding_model

        self._collection = self._client.get_or_create_collection(
            name=collection_name,
            metadata=collection_meta,
        )

    def count(self) -> int:
        """Return total indexed chunks in the collection."""
        return self._collection.count()

    def get_document_hashes(self) -> dict[str, str]:
        """Return mapping of document_id -> file_hash currently stored."""
        if self._collection.count() == 0:
            return {}
        result = self._collection.get(include=["metadatas"])
        hashes: dict[str, str] = {}
        for meta in result.get("metadatas") or []:
            if not meta:
                continue
            doc_id = meta.get("document_id")
            file_hash = meta.get("file_hash")
            if doc_id and file_hash:
                hashes[str(doc_id)] = str(file_hash)
        return hashes

    def delete_document(self, document_id: str) -> None:
        """Delete all chunks belonging to a document_id."""
        self._collection.delete(where={"document_id": document_id})

    def upsert_chunks(
        self,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]],
    ) -> None:
        """Upsert chunks and their embeddings into ChromaDB."""
        if len(chunks) != len(embeddings):
            raise IngestionError(
                f"Chunk/embedding count mismatch: {len(chunks)} vs {len(embeddings)}."
            )
        if not chunks:
            return

        ids = [chunk.chunk_id for chunk in chunks]
        documents = [chunk.text for chunk in chunks]
        metadatas = [dict(chunk.metadata) for chunk in chunks]

        self._collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )
