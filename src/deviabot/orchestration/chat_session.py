"""Conversational session service decoupled from Streamlit UI."""

from dataclasses import dataclass, field

from deviabot.core.exceptions import DevIABotError
from deviabot.core.models import ChatMessage
from deviabot.generation.rag_pipeline import RAGPipeline, RAGResult


@dataclass
class ChatTurnOutcome:
    """Result of processing a single user turn in a chat session."""

    user_message: ChatMessage
    assistant_message: ChatMessage
    rag_result: RAGResult | None = None
    error_message: str | None = None


@dataclass
class ChatSessionService:
    """Manages session history and delegates queries to RAGPipeline."""

    pipeline: RAGPipeline
    max_history_messages: int = 20
    messages: list[ChatMessage] = field(default_factory=list)

    def clear(self) -> None:
        """Reset conversation history for a new conversation."""
        self.messages.clear()

    def _append_message(self, message: ChatMessage) -> None:
        self.messages.append(message)
        if self.max_history_messages > 0 and len(self.messages) > self.max_history_messages:
            self.messages = self.messages[-self.max_history_messages :]

    def send_message(self, prompt: str, strategy: str | None = None) -> ChatTurnOutcome:
        """Process a user prompt through RAGPipeline and update session history."""
        cleaned = prompt.strip()
        user_msg = ChatMessage(role="user", content=cleaned)
        self._append_message(user_msg)

        try:
            result = self.pipeline.query(cleaned, strategy=strategy)
            assistant_msg = ChatMessage(
                role="assistant",
                content=result.answer,
                sources=list(result.sources),
            )
            self._append_message(assistant_msg)
            return ChatTurnOutcome(
                user_message=user_msg,
                assistant_message=assistant_msg,
                rag_result=result,
            )
        except DevIABotError as exc:
            err_text = f"Não foi possível processar sua pergunta: {exc}"
            assistant_msg = ChatMessage(role="assistant", content=err_text, sources=[])
            self._append_message(assistant_msg)
            return ChatTurnOutcome(
                user_message=user_msg,
                assistant_message=assistant_msg,
                error_message=err_text,
            )
        except Exception:
            err_text = "Ocorreu um erro inesperado ao consultar os provedores. Tente novamente."
            assistant_msg = ChatMessage(role="assistant", content=err_text, sources=[])
            self._append_message(assistant_msg)
            return ChatTurnOutcome(
                user_message=user_msg,
                assistant_message=assistant_msg,
                error_message=err_text,
            )
