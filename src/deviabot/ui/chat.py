"""Streamlit conversational UI components for DevIABot."""

from typing import Any

import streamlit as st

from deviabot.core.models import ChatMessage
from deviabot.orchestration.chat_session import ChatSessionService


def format_source_label(source: dict[str, Any]) -> str:
    """Format a traceable source entry for display."""
    idx = source.get("source_index", "?")
    filename = source.get("filename") or source.get("source_path", "documento")
    page_start = source.get("page_start")
    page_end = source.get("page_end")
    if page_start is None:
        page_str = "s/p"
    elif page_end is None or page_end == page_start:
        page_str = f"p. {page_start}"
    else:
        page_str = f"pp. {page_start}-{page_end}"
    chunk_id = source.get("chunk_id", "")
    return f"[FONTE {idx}] {filename} ({page_str}) — `{chunk_id}`"


def render_sources(sources: list[dict[str, Any]]) -> None:
    """Render traceable sources inside an expander."""
    if not sources:
        return
    with st.expander(f"Fontes consultadas ({len(sources)})", expanded=False):
        for src in sources:
            st.markdown(f"- {format_source_label(src)}")


def render_chat_interface(
    session_service: ChatSessionService,
    default_strategy: str = "hybrid",
) -> None:
    """Render the conversational chat interface using Streamlit session state."""
    with st.sidebar:
        st.subheader("Consultoria Técnica (RAG)")
        strategies = ["hybrid", "bm25", "vector"]
        default_idx = strategies.index(default_strategy) if default_strategy in strategies else 0
        selected_strategy = st.selectbox(
            "Estratégia de recuperação",
            options=strategies,
            index=default_idx,
            help="Escolha entre recuperação híbrida (RRF), lexical (BM25) ou vetorial (ChromaDB).",
        )
        if st.button("Nova conversa", use_container_width=True):
            session_service.clear()
            st.rerun()

    for msg in session_service.messages:
        with st.chat_message(msg.role):
            st.markdown(msg.content)
            if msg.role == "assistant" and msg.sources:
                render_sources(msg.sources)

    if prompt := st.chat_input("Faça uma pergunta técnica sobre desenvolvimento ou IA..."):
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Consultando base documental e gerando resposta..."):
                outcome = session_service.send_message(prompt, strategy=selected_strategy)

            if outcome.error_message:
                st.error(outcome.error_message)
            elif outcome.rag_result and outcome.rag_result.abstained:
                st.warning(outcome.assistant_message.content)
            else:
                st.markdown(outcome.assistant_message.content)
                render_sources(outcome.assistant_message.sources)
