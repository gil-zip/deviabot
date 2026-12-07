"""Tokenization and traceable recursive chunking for extracted documents."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
import re

import tiktoken

from deviabot.core.models import DocumentChunk
from deviabot.ingestion.pdf_extractor import ExtractedDocument


class Tokenizer(ABC):
    """Abstract tokenizer interface for chunk size measurement."""

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """Count tokens in text."""

    @abstractmethod
    def encode(self, text: str) -> list[int]:
        """Encode text into token ids."""

    @abstractmethod
    def decode(self, tokens: list[int]) -> str:
        """Decode token ids back into text."""


class TiktokenTokenizer(Tokenizer):
    """Tokenizer backed by tiktoken."""

    def __init__(self, model_name: str | None = None, encoding_name: str = "cl100k_base") -> None:
        if model_name:
            try:
                self._encoding = tiktoken.encoding_for_model(model_name)
            except KeyError:
                self._encoding = tiktoken.get_encoding(encoding_name)
        else:
            self._encoding = tiktoken.get_encoding(encoding_name)

    def count_tokens(self, text: str) -> int:
        return len(self._encoding.encode(text))

    def encode(self, text: str) -> list[int]:
        return self._encoding.encode(text)

    def decode(self, tokens: list[int]) -> str:
        return self._encoding.decode(tokens)


@dataclass(frozen=True)
class _TextBlock:
    text: str
    page_number: int


def _split_into_paragraphs(text: str) -> list[str]:
    parts = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    return parts if parts else ([text.strip()] if text.strip() else [])


def _split_oversized_text(
    text: str,
    tokenizer: Tokenizer,
    max_tokens: int,
    overlap_tokens: int,
) -> list[str]:
    """Split a single oversized block by sentences or token windows."""
    if tokenizer.count_tokens(text) <= max_tokens:
        return [text]

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    if len(sentences) > 1:
        pieces: list[str] = []
        current: list[str] = []
        for sentence in sentences:
            candidate = " ".join(current + [sentence]).strip()
            if current and tokenizer.count_tokens(candidate) > max_tokens:
                pieces.append(" ".join(current).strip())
                current = [sentence]
            else:
                current.append(sentence)
        if current:
            pieces.append(" ".join(current).strip())

        final_pieces: list[str] = []
        for piece in pieces:
            if tokenizer.count_tokens(piece) <= max_tokens:
                final_pieces.append(piece)
            else:
                final_pieces.extend(
                    _slice_by_tokens(piece, tokenizer, max_tokens, overlap_tokens)
                )
        return final_pieces

    return _slice_by_tokens(text, tokenizer, max_tokens, overlap_tokens)


def _slice_by_tokens(
    text: str,
    tokenizer: Tokenizer,
    max_tokens: int,
    overlap_tokens: int,
) -> list[str]:
    tokens = tokenizer.encode(text)
    if len(tokens) <= max_tokens:
        return [text]

    step = max(1, max_tokens - overlap_tokens)
    slices: list[str] = []
    for start in range(0, len(tokens), step):
        end = min(start + max_tokens, len(tokens))
        chunk_text = tokenizer.decode(tokens[start:end]).strip()
        if chunk_text:
            slices.append(chunk_text)
        if end >= len(tokens):
            break
    return slices


def chunk_document(
    document: ExtractedDocument,
    max_tokens: int = 700,
    overlap_tokens: int = 100,
    min_tokens: int = 50,
    tokenizer: Tokenizer | None = None,
) -> list[DocumentChunk]:
    """Segment an extracted document into traceable chunks with overlap."""
    if not document.pages:
        return []

    tok = tokenizer or TiktokenTokenizer()

    # Build ordered blocks preserving page origin.
    blocks: list[_TextBlock] = []
    for page in document.pages:
        for para in _split_into_paragraphs(page.normalized_text):
            for piece in _split_oversized_text(para, tok, max_tokens, overlap_tokens):
                if piece.strip():
                    blocks.append(_TextBlock(text=piece.strip(), page_number=page.page_number))

    if not blocks:
        return []

    # Group blocks into chunks respecting max_tokens and applying overlap.
    raw_chunks: list[tuple[str, int, int]] = []
    current_blocks: list[_TextBlock] = []

    for block in blocks:
        candidate_text = "\n\n".join([b.text for b in current_blocks] + [block.text])
        if current_blocks and tok.count_tokens(candidate_text) > max_tokens:
            chunk_text = "\n\n".join(b.text for b in current_blocks)
            raw_chunks.append(
                (chunk_text, current_blocks[0].page_number, current_blocks[-1].page_number)
            )
            # Keep trailing blocks within overlap_tokens budget for context continuity.
            overlap_blocks: list[_TextBlock] = []
            for prev in reversed(current_blocks):
                candidate_overlap = "\n\n".join(
                    [prev.text] + [b.text for b in overlap_blocks]
                )
                if tok.count_tokens(candidate_overlap) <= overlap_tokens:
                    overlap_blocks.insert(0, prev)
                else:
                    break
            # Ensure progress even if overlap_blocks + block exceeds max_tokens.
            if overlap_blocks and tok.count_tokens(
                "\n\n".join([b.text for b in overlap_blocks] + [block.text])
            ) <= max_tokens:
                current_blocks = overlap_blocks + [block]
            else:
                current_blocks = [block]
        else:
            current_blocks.append(block)

    if current_blocks:
        chunk_text = "\n\n".join(b.text for b in current_blocks)
        raw_chunks.append(
            (chunk_text, current_blocks[0].page_number, current_blocks[-1].page_number)
        )

    # Merge trailing small chunk below min_tokens into previous chunk if within limit.
    if len(raw_chunks) > 1 and tok.count_tokens(raw_chunks[-1][0]) < min_tokens:
        prev_text, prev_start, _ = raw_chunks[-2]
        last_text, _, last_end = raw_chunks[-1]
        merged = f"{prev_text}\n\n{last_text}".strip()
        if tok.count_tokens(merged) <= max_tokens + min_tokens:
            raw_chunks[-2] = (merged, prev_start, last_end)
            raw_chunks.pop()

    chunks: list[DocumentChunk] = []
    for idx, (text, page_start, page_end) in enumerate(raw_chunks):
        token_count = tok.count_tokens(text)
        chunk_id = f"{document.document_id}::chunk_{idx:04d}"
        chunks.append(
            DocumentChunk(
                chunk_id=chunk_id,
                document_id=document.document_id,
                source_path=document.source_path,
                page_number=page_start,
                text=text,
                metadata={
                    "chunk_id": chunk_id,
                    "document_id": document.document_id,
                    "filename": document.filename,
                    "source_path": document.source_path,
                    "page_start": page_start,
                    "page_end": page_end,
                    "chunk_index": idx,
                    "token_count": token_count,
                    "file_hash": document.file_hash,
                    "title": document.title or "",
                },
            )
        )

    return chunks
