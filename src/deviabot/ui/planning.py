"""Streamlit UI for progressive project planning."""

import streamlit as st

from deviabot.core.exceptions import PlanningError
from deviabot.orchestration.planning_service import PlanningService


def render_planning_interface(planning_service: PlanningService) -> None:
    """Render the progressive project planning chat and structured summary."""
    col_chat, col_summary = st.columns([3, 2])

    with col_summary:
        st.subheader("Resumo Estruturado do Projeto")
        if st.button("Novo planejamento", use_container_width=True):
            planning_service.reset()
            st.rerun()

        st.markdown(planning_service.plan.to_summary_markdown())

        if not planning_service.plan.confirmed_by_user:
            gaps = planning_service.plan.identify_gaps()
            essential_suggestions = planning_service.plan.essential_pending_suggestions()
            if essential_suggestions:
                st.warning("Resolva as sugestões essenciais antes de confirmar: " + "; ".join(essential_suggestions))
            elif not gaps:
                if st.button(
                    "Confirmar planejamento",
                    type="primary",
                    use_container_width=True,
                ):
                    try:
                        planning_service.confirm_plan()
                        st.success("Planejamento confirmado! Pronto para a etapa de Harness.")
                        st.rerun()
                    except PlanningError as exc:
                        st.error(str(exc))
        else:
            st.success("Planejamento confirmado pelo usuário.")

    with col_chat:
        st.subheader("Conversa de Planejamento")
        if not planning_service.messages:
            st.info(
                "Descreva sua ideia de projeto para iniciar o levantamento progressivo "
                "de requisitos, restrições e arquitetura."
            )

        for msg in planning_service.messages:
            with st.chat_message(msg.role):
                st.markdown(msg.content)

        if prompt := st.chat_input(
            "Descreva seu projeto, responda às perguntas ou solicite ajustes...",
            key="planning_chat_input",
        ):
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                with st.spinner("Analisando informações e atualizando planejamento..."):
                    outcome = planning_service.process_message(prompt)
                if outcome.error_message:
                    st.error(outcome.error_message)
                else:
                    st.markdown(outcome.assistant_reply)
            st.rerun()
