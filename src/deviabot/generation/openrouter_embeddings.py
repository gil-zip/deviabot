"""OpenRouter embedding provider adapter."""

import time
from typing import Any

from openai import APIConnectionError, APIError, APITimeoutError, OpenAI, RateLimitError

from deviabot.core.exceptions import ProviderError
from deviabot.generation.providers import EmbeddingProvider


class OpenRouterEmbeddingProvider(EmbeddingProvider):
    """Embedding provider using an OpenAI-compatible OpenRouter endpoint."""

    def __init__(
        self,
        api_key: str,
        model: str,
        base_url: str = "https://openrouter.ai/api/v1",
        timeout_seconds: float = 60.0,
        batch_size: int = 32,
        max_retries: int = 3,
        client: Any | None = None,
    ) -> None:
        if not api_key:
            raise ProviderError("API key is required for OpenRouterEmbeddingProvider.")
        if not model:
            raise ProviderError("Model identifier is required for OpenRouterEmbeddingProvider.")

        self.model = model
        self.base_url = base_url
        self.timeout_seconds = timeout_seconds
        self.batch_size = max(1, batch_size)
        self.max_retries = max(1, max_retries)
        self._expected_dimension: int | None = None
        self._client = client or OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout_seconds,
        )

    @property
    def dimension(self) -> int | None:
        """Return validated embedding vector dimension once known."""
        return self._expected_dimension

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Generate and validate embeddings in batches."""
        if not texts:
            return []

        all_vectors: list[list[float]] = []
        for start in range(0, len(texts), self.batch_size):
            batch = texts[start : start + self.batch_size]
            vectors = self._request_batch_with_retry(batch)
            self._validate_vectors(vectors, expected_count=len(batch))
            all_vectors.extend(vectors)
        return all_vectors

    def _request_batch_with_retry(self, batch: list[str]) -> list[list[float]]:
        last_error: Exception | None = None
        for attempt in range(1, self.max_retries + 1):
            try:
                response = self._client.embeddings.create(
                    model=self.model,
                    input=batch,
                )
                data = getattr(response, "data", None)
                if not data:
                    raise ProviderError("Embedding provider returned empty data.")
                sorted_items = sorted(data, key=lambda item: getattr(item, "index", 0))
                return [list(item.embedding) for item in sorted_items]
            except (RateLimitError, APIConnectionError, APITimeoutError) as exc:
                last_error = exc
                if attempt < self.max_retries:
                    time.sleep(min(2.0 ** (attempt - 1), 8.0))
                    continue
                raise ProviderError(
                    f"Transient error calling embedding provider after {self.max_retries} attempts: {exc}"
                ) from exc
            except APIError as exc:
                raise ProviderError(f"Embedding provider API error: {exc}") from exc
            except ProviderError:
                raise
            except Exception as exc:
                raise ProviderError(f"Unexpected embedding provider failure: {exc}") from exc

        raise ProviderError(f"Failed to obtain embeddings: {last_error}")

    def _validate_vectors(self, vectors: list[list[float]], expected_count: int) -> None:
        if len(vectors) != expected_count:
            raise ProviderError(
                f"Embedding count mismatch: expected {expected_count}, got {len(vectors)}."
            )

        for vec in vectors:
            if not vec or not isinstance(vec, list):
                raise ProviderError("Embedding provider returned an empty or invalid vector.")
            dim = len(vec)
            if self._expected_dimension is None:
                self._expected_dimension = dim
            elif dim != self._expected_dimension:
                raise ProviderError(
                    f"Inconsistent embedding dimension: expected {self._expected_dimension}, got {dim}."
                )
