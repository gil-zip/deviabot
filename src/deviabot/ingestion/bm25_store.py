"""Synchronized lexical corpus persistence for BM25 retrieval."""

from dataclasses import asdict
import json
from pathlib import Path
import re
from typing import Any

from deviabot.core.models import DocumentChunk


def tokenize_lexical(text: str) -> list[str]:
    """Tokenize text for BM25 while preserving technical terms and acronyms."""
    return re.findall(r"[a-zA-ZÀ-ÿ0-9_.-]+", text.lower())


class BM25CorpusStore:
    """Persist and update chunks for BM25 synchronized with ChromaDB."""

    def __init__(self, store_path: Path | str) -> None:
        self.store_path = Path(store_path)
        self.store_path.parent.mkdir(parents=True, exist_ok=True)
        self._records: dict[str, dict[str, Any]] = {}
        self._load()

    def _load(self) -> None:
        if not self.store_path.exists():
            self._records = {}
            return
        with self.store_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        items = data.get("chunks", []) if isinstance(data, dict) else []
        self._records = {item["chunk_id"]: item for item in items if "chunk_id" in item}

    def save(self) -> None:
        """Persist synchronized BM25 corpus to JSON."""
        ordered = sorted(
            self._records.values(),
            key=lambda item: (item.get("document_id", ""), item.get("chunk_id", "")),
        )
        payload = {
            "total_chunks": len(ordered),
            "chunks": ordered,
        }
        with self.store_path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    def count(self) -> int:
        """Return total chunks stored for BM25."""
        return len(self._records)

    def delete_document(self, document_id: str) -> None:
        """Remove all chunks belonging to a document_id."""
        to_delete = [
            cid for cid, rec in self._records.items() if rec.get("document_id") == document_id
        ]
        for cid in to_delete:
            del self._records[cid]

    def upsert_chunks(self, chunks: list[DocumentChunk]) -> None:
        """Add or update chunks in the lexical store."""
        for chunk in chunks:
            record = asdict(chunk)
            record["lexical_tokens"] = tokenize_lexical(chunk.text)
            self._records[chunk.chunk_id] = record
