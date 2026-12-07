"""Streamlit entry point for DevIABot."""

import streamlit as st

from deviabot.core.config import get_api_key, load_settings
from deviabot.core.exceptions import ConfigurationError, DevIABotError
from deviabot.core.logging import setup_logging
from deviabot.generation.openrouter_llm import OpenRouterLLMProvider
from deviabot.generation.rag_pipeline import build_rag_pipeline_from_settings
from deviabot.orchestration.chat_session import ChatSessionService
from deviabot.orchestration.planning_service import PlanningService
from deviabot.ui.chat import render_chat_interface
from deviabot.ui.harness import render_harness_interface
from deviabot.ui.planning import render_planning_interface


def _get_or_create_session_service(settings: dict) -> ChatSessionService:
    if "chat_session_service" not in st.session_state:
        pipeline = build_rag_pipeline_from_settings(settings=settings)
        max_hist = int(settings.get("conversation", {}).get("max_history_messages", 20))
        st.session_state["chat_session_service"] = ChatSessionService(
            pipeline=pipeline,
            max_history_messages=max_hist,
        )
    return st.session_state["chat_session_service"]


def _get_or_create_planning_service(settings: dict) -> PlanningService:
    if "planning_service" not in st.session_state:
        llm_cfg = settings["providers"]["llm"]
        api_key = get_api_key(settings)
        llm = OpenRouterLLMProvider(
            api_key=api_key,
            model=llm_cfg["model"],
            base_url=llm_cfg.get("base_url", "https://openrouter.ai/api/v1"),
            default_temperature=float(llm_cfg.get("temperature", 0.2)),
            default_max_tokens=int(llm_cfg.get("max_tokens", 2000)),
            timeout_seconds=float(llm_cfg.get("timeout_seconds", 60)),
        )
        st.session_state["planning_service"] = PlanningService(llm_provider=llm)
    return st.session_state["planning_service"]


def main() -> None:
    """Initialize configuration, logging, and render the application tabs."""
    try:
        settings = load_settings()
    except ConfigurationError as exc:
        st.set_page_config(page_title="DevIABot", page_icon="🤖", layout="wide")
        st.error(f"Erro de configuração: {exc}")
        return

    secret_vars = list(settings.get("environment_variables", {}).values())
    logger = setup_logging(settings.get("logging"), secret_env_vars=secret_vars)
    logger.info("DevIABot UI started in '%s' mode.", settings["app"].get("environment"))

    ui_cfg = settings["ui"]
    st.set_page_config(
        page_title=ui_cfg.get("page_title", "DevIABot"),
        page_icon=ui_cfg.get("page_icon", "🤖"),
        layout=ui_cfg.get("layout", "wide"),
        initial_sidebar_state=ui_cfg.get("initial_sidebar_state", "expanded"),
    )

    st.title(f"{ui_cfg.get('page_icon', '🤖')} {settings['app'].get('name', 'DevIABot')}")
    st.caption("Consultoria técnica com RAG e planejamento estruturado de projetos.")

    tab_rag, tab_planning, tab_harness = st.tabs(
        ["Consultoria Técnica (RAG)", "Planejamento de Projetos", "Geração de Harness"]
    )

    with tab_rag:
        try:
            session_service = _get_or_create_session_service(settings)
            default_strategy = settings.get("retrieval", {}).get("default_strategy", "hybrid")
            render_chat_interface(session_service, default_strategy=default_strategy)
        except DevIABotError as exc:
            st.error(f"Não foi possível inicializar o pipeline RAG: {exc}")

    with tab_planning:
        try:
            planning_service = _get_or_create_planning_service(settings)
            render_planning_interface(planning_service)
        except DevIABotError as exc:
            st.error(f"Não foi possível inicializar o planejamento: {exc}")

    with tab_harness:
        try:
            planning_service = _get_or_create_planning_service(settings)
            render_harness_interface(planning_service.plan, settings=settings)
        except DevIABotError as exc:
            st.error(f"Não foi possível inicializar a geração de Harness: {exc}")


if __name__ == "__main__":
    main()
