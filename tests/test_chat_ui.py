"""Functional and integration tests for Stage 4 conversational interface."""

from deviabot.core.exceptions import ProviderError
from deviabot.generation.prompts import ABSTENTION_MESSAGE
from deviabot.generation.rag_pipeline import RAGResult
from deviabot.orchestration.chat_session import ChatSessionService
from deviabot.ui.chat import format_source_label


class _FakePipeline:
    def __init__(self, mode: str = "normal") -> None:
        self.mode = mode
        self.calls: list[tuple[str, str | None]] = []

    def query(self, question: str, strategy: str | None = None) -> RAGResult:
        self.calls.append((question, strategy))
        if self.mode == "abstain":
            return RAGResult(
                question=question,
                answer=ABSTENTION_MESSAGE,
                strategy=strategy or "hybrid",
                abstained=True,
                sources=[],
            )
        if self.mode == "provider_error":
            raise ProviderError("OpenRouter timeout")
        if self.mode == "unexpected_error":
            raise RuntimeError("boom")
        return RAGResult(
            question=question,
            answer="Resposta fundamentada [FONTE 1].",
            strategy=strategy or "hybrid",
            abstained=False,
            sources=[
                {
                    "source_index": 1,
                    "chunk_id": "doc_1::chunk_0000",
                    "filename": "guia.pdf",
                    "page_start": 3,
                    "page_end": 3,
                }
            ],
        )


def test_chat_session_send_history_and_clear():
    pipeline = _FakePipeline(mode="normal")
    service = ChatSessionService(pipeline=pipeline, max_history_messages=4)

    outcome = service.send_message("O que é RRF?", strategy="hybrid")
    assert outcome.error_message is None
    assert outcome.rag_result is not None
    assert outcome.rag_result.abstained is False
    assert len(service.messages) == 2
    assert service.messages[1].sources[0]["filename"] == "guia.pdf"

    # Exceed max_history_messages (4)
    service.send_message("Pergunta 2", strategy="bm25")
    service.send_message("Pergunta 3", strategy="vector")
    assert len(service.messages) == 4
    assert pipeline.calls[-1] == ("Pergunta 3", "vector")

    service.clear()
    assert service.messages == []


def test_chat_session_abstention_and_errors():
    abstain_service = ChatSessionService(pipeline=_FakePipeline(mode="abstain"))
    res_abstain = abstain_service.send_message("Tema inexistente")
    assert res_abstain.rag_result is not None
    assert res_abstain.rag_result.abstained is True
    assert res_abstain.assistant_message.sources == []

    err_service = ChatSessionService(pipeline=_FakePipeline(mode="provider_error"))
    res_err = err_service.send_message("Pergunta")
    assert res_err.error_message is not None
    assert "OpenRouter timeout" in res_err.error_message

    unexpected_service = ChatSessionService(pipeline=_FakePipeline(mode="unexpected_error"))
    res_unexp = unexpected_service.send_message("Pergunta")
    assert res_unexp.error_message is not None
    assert "erro inesperado" in res_unexp.error_message.lower()


def test_format_source_label():
    single = format_source_label(
        {"source_index": 1, "filename": "rag.pdf", "page_start": 5, "page_end": 5, "chunk_id": "c1"}
    )
    assert single == "[FONTE 1] rag.pdf (p. 5) — `c1`"

    span = format_source_label(
        {"source_index": 2, "filename": "rag.pdf", "page_start": 5, "page_end": 7, "chunk_id": "c2"}
    )
    assert span == "[FONTE 2] rag.pdf (pp. 5-7) — `c2`"
