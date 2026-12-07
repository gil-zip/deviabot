"""Abstract interfaces for external LLM and embedding providers."""

from abc import ABC, abstractmethod
from typing import Any

from deviabot.core.models import GenerationResponse


class LLMProvider(ABC):
    """Abstract base class for chat/text generation providers."""

    @abstractmethod
    def generate(
        self,
        messages: list[dict[str, str]],
        temperature: float | None = None,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> GenerationResponse:
        """Generate a response from a list of chat messages."""


class EmbeddingProvider(ABC):
    """Abstract base class for text embedding providers."""

    @abstractmethod
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Generate embedding vectors for a batch of texts."""

    def embed_query(self, query: str) -> list[float]:
        """Generate an embedding vector for a single query string."""
        vectors = self.embed_texts([query])
        return vectors[0] if vectors else []
