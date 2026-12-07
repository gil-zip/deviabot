"""Shared data structures across DevIABot modules."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class DocumentChunk:
    """Represents an indexed text segment with traceable metadata."""

    chunk_id: str
    document_id: str
    source_path: str
    page_number: int | None
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RetrievedChunk:
    """Represents a retrieved chunk with its ranking score and strategy."""

    chunk: DocumentChunk
    score: float
    rank: int
    strategy: str


@dataclass(frozen=True)
class ChatMessage:
    """Represents a single message in a conversational session."""

    role: str
    content: str
    sources: list[dict[str, Any]] = field(default_factory=list)


@dataclass(frozen=True)
class GenerationResponse:
    """Represents a standardized response from an LLM provider."""

    content: str
    model: str
    provider: str
    usage: dict[str, int] = field(default_factory=dict)
    latency_ms: float = 0.0
