"""OpenRouter LLM provider adapter."""

import time
from typing import Any

from openai import APIConnectionError, APIError, APITimeoutError, OpenAI, RateLimitError

from deviabot.core.exceptions import ProviderError
from deviabot.core.models import GenerationResponse
from deviabot.generation.providers import LLMProvider


class OpenRouterLLMProvider(LLMProvider):
    """LLM provider using an OpenAI-compatible OpenRouter endpoint."""

    def __init__(
        self,
        api_key: str,
        model: str,
        base_url: str = "https://openrouter.ai/api/v1",
        default_temperature: float = 0.2,
        default_max_tokens: int = 2000,
        timeout_seconds: float = 60.0,
        max_retries: int = 3,
        client: Any | None = None,
    ) -> None:
        if not api_key:
            raise ProviderError("API key is required for OpenRouterLLMProvider.")
        if not model:
            raise ProviderError("Model identifier is required for OpenRouterLLMProvider.")

        self.model = model
        self.base_url = base_url
        self.default_temperature = default_temperature
        self.default_max_tokens = default_max_tokens
        self.timeout_seconds = timeout_seconds
        self.max_retries = max(1, max_retries)
        self._client = client or OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout_seconds,
        )

    def generate(
        self,
        messages: list[dict[str, str]],
        temperature: float | None = None,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> GenerationResponse:
        """Generate a chat completion with retry on transient errors."""
        if not messages:
            raise ProviderError("Messages list cannot be empty.")

        temp = self.default_temperature if temperature is None else temperature
        tokens = self.default_max_tokens if max_tokens is None else max_tokens

        start = time.perf_counter()
        last_error: Exception | None = None
        for attempt in range(1, self.max_retries + 1):
            try:
                response = self._client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temp,
                    max_tokens=tokens,
                    **kwargs,
                )
                choices = getattr(response, "choices", None)
                if not choices:
                    raise ProviderError("LLM provider returned empty choices.")
                content = getattr(choices[0].message, "content", None)
                if content is None:
                    raise ProviderError("LLM provider returned empty message content.")

                usage_obj = getattr(response, "usage", None)
                usage = {}
                if usage_obj is not None:
                    usage = {
                        "prompt_tokens": int(getattr(usage_obj, "prompt_tokens", 0) or 0),
                        "completion_tokens": int(getattr(usage_obj, "completion_tokens", 0) or 0),
                        "total_tokens": int(getattr(usage_obj, "total_tokens", 0) or 0),
                    }

                return GenerationResponse(
                    content=str(content).strip(),
                    model=self.model,
                    provider="openrouter",
                    usage=usage,
                    latency_ms=round((time.perf_counter() - start) * 1000, 2),
                )
            except (RateLimitError, APIConnectionError, APITimeoutError) as exc:
                last_error = exc
                if attempt < self.max_retries:
                    time.sleep(min(2.0 ** (attempt - 1), 8.0))
                    continue
                raise ProviderError(
                    f"Transient error calling LLM provider after {self.max_retries} attempts: {exc}"
                ) from exc
            except APIError as exc:
                raise ProviderError(f"LLM provider API error: {exc}") from exc
            except ProviderError:
                raise
            except Exception as exc:
                raise ProviderError(f"Unexpected LLM provider failure: {exc}") from exc

        raise ProviderError(f"Failed to generate response: {last_error}")
