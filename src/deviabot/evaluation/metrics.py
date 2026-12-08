"""RAGAS 0.4.4 metric construction and per-sample score collection."""

import asyncio
from dataclasses import dataclass
import os
from typing import Any

from deviabot.core.exceptions import EvaluationError

METRIC_NAMES = (
    "faithfulness",
    "response_relevancy",
    "context_precision",
    "context_recall",
)


@dataclass(frozen=True)
class MetricBatchResult:
    scores: list[dict[str, float | None]]
    errors: list[dict[str, str]]
    elapsed_ms: list[float]
    http_requests: int


class RagasMetricEvaluator:
    """Evaluate compatible single-turn samples using configured RAGAS metrics."""

    def __init__(self, settings: dict[str, Any], metrics: dict[str, Any] | None = None) -> None:
        self.settings = settings
        self._metrics = metrics

    def evaluate_samples(self, samples: list[dict[str, Any]]) -> MetricBatchResult:
        """Score samples independently, retaining per-metric errors and timings."""
        if not samples:
            return MetricBatchResult([], [], [], 0)

        request_count = [0]
        client = None
        http_client = None
        metrics = self._metrics
        if metrics is None:
            metrics, client, http_client = self._create_metrics(request_count)

        async def _evaluate() -> tuple[list[dict[str, float | None]], list[dict[str, str]], list[float]]:
            import time

            all_scores: list[dict[str, float | None]] = []
            all_errors: list[dict[str, str]] = []
            elapsed_times: list[float] = []
            for sample in samples:
                started = time.perf_counter()
                scores: dict[str, float | None] = {}
                errors: dict[str, str] = {}
                metric_inputs = {
                    "faithfulness": {
                        "user_input": sample["user_input"],
                        "response": sample["response"],
                        "retrieved_contexts": sample["retrieved_contexts"],
                    },
                    "response_relevancy": {
                        "user_input": sample["user_input"],
                        "response": sample["response"],
                    },
                    "context_precision": {
                        "user_input": sample["user_input"],
                        "reference": sample["reference"],
                        "retrieved_contexts": sample["retrieved_contexts"],
                    },
                    "context_recall": {
                        "user_input": sample["user_input"],
                        "reference": sample["reference"],
                        "retrieved_contexts": sample["retrieved_contexts"],
                    },
                }
                for name in METRIC_NAMES:
                    try:
                        result = await metrics[name].ascore(**metric_inputs[name])
                        value = float(result.value)
                        scores[name] = value if 0.0 <= value <= 1.0 else None
                        if scores[name] is None:
                            errors[name] = "A métrica retornou valor fora do intervalo [0, 1]."
                    except Exception as exc:  # keep remaining metric results available
                        scores[name] = None
                        errors[name] = f"{type(exc).__name__}: {_redact_secret(str(exc), self.settings)}"
                all_scores.append(scores)
                all_errors.append(errors)
                elapsed_times.append(round((time.perf_counter() - started) * 1000, 2))
            return all_scores, all_errors, elapsed_times

        try:
            scores, errors, elapsed = asyncio.run(_evaluate())
        except Exception as exc:
            raise EvaluationError(f"Falha ao executar métricas RAGAS: {exc}") from exc
        finally:
            if client is not None:
                asyncio.run(client.close())
            elif http_client is not None:
                asyncio.run(http_client.aclose())

        return MetricBatchResult(scores, errors, elapsed, request_count[0])

    def _create_metrics(self, request_count: list[int]):
        try:
            import httpx
            from openai import AsyncOpenAI
            from ragas.embeddings.base import embedding_factory
            from ragas.llms import llm_factory
            from ragas.metrics.collections import (
                AnswerRelevancy,
                ContextPrecisionWithReference,
                ContextRecall,
                Faithfulness,
            )
        except ImportError as exc:
            raise EvaluationError(f"Dependência necessária para RAGAS ausente: {exc}") from exc

        evaluator_cfg = self.settings["providers"]["evaluator"]
        embedding_cfg = self.settings["providers"]["embeddings"]
        api_cfg = self.settings.get("providers", {})
        if evaluator_cfg.get("provider") not in ("openrouter", "openai"):
            raise EvaluationError(
                f"Provedor avaliador não compatível com o adaptador OpenAI: {evaluator_cfg.get('provider')}"
            )

        api_key_name = self.settings.get("environment_variables", {}).get("openrouter_api_key")
        import os

        api_key = os.getenv(api_key_name or "", "").strip()
        if not api_key:
            raise EvaluationError(
                f"A variável de ambiente {api_key_name or 'OPENROUTER_API_KEY'} não está configurada."
            )

        async def count_request(_request):
            request_count[0] += 1

        http_client = httpx.AsyncClient(
            timeout=float(evaluator_cfg.get("timeout_seconds", 120)),
            event_hooks={"request": [count_request]},
        )
        client = AsyncOpenAI(
            api_key=api_key,
            base_url=evaluator_cfg.get("base_url", "https://openrouter.ai/api/v1"),
            timeout=float(evaluator_cfg.get("timeout_seconds", 120)),
            http_client=http_client,
        )
        llm = llm_factory(
            model=evaluator_cfg["model"],
            provider="openai",
            client=client,
            temperature=float(evaluator_cfg.get("temperature", 0.0)),
        )
        embeddings = embedding_factory(
            provider="openai",
            model=embedding_cfg["model"],
            client=client,
        )
        metrics = {
            "faithfulness": Faithfulness(llm=llm, name="faithfulness"),
            "response_relevancy": AnswerRelevancy(
                llm=llm, embeddings=embeddings, name="response_relevancy"
            ),
            "context_precision": ContextPrecisionWithReference(
                llm=llm, name="context_precision"
            ),
            "context_recall": ContextRecall(llm=llm, name="context_recall"),
        }
        return metrics, client, http_client


def _redact_secret(message: str, settings: dict[str, Any]) -> str:
    env_name = settings.get("environment_variables", {}).get("openrouter_api_key", "")
    secret = os.getenv(env_name, "") if env_name else ""
    return message.replace(secret, "[REDACTED]") if secret else message
