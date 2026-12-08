"""Streamlit UI for reviewing, editing, and exporting Harness artifacts."""

from pathlib import Path

import streamlit as st

from deviabot.core.config import get_project_root
from deviabot.core.exceptions import HarnessError
from deviabot.harness.exporter import export_harness_zip
from deviabot.harness.generator import HarnessGenerator
from deviabot.harness.models import HARNESS_FILENAMES, HarnessBundle, plan_fingerprint
from deviabot.orchestration.planning_models import ProjectPlan


def render_harness_interface(plan: ProjectPlan, settings: dict) -> None:
    """Render Harness generation, individual review, and ZIP export."""
    st.subheader("Geração e Exportação de Harness")

    if not plan.confirmed_by_user or plan.stage != "confirmed":
        st.warning(
            "Para gerar os documentos de Harness, conclua e confirme o planejamento "
            "na aba **Planejamento de Projetos**."
        )
        return

    generator = HarnessGenerator()

    bundle: HarnessBundle | None = st.session_state.get("harness_bundle")
    if bundle is not None and bundle.source_plan_fingerprint != plan_fingerprint(plan):
        bundle.invalidated = True
        bundle.reviewed_and_confirmed = False
        bundle.reviewed_documents_fingerprint = ""
        st.session_state.pop("harness_bundle", None)
        for filename in HARNESS_FILENAMES:
            st.session_state.pop(f"editor_{filename}", None)
            st.session_state.pop(f"select_{filename}", None)
            st.session_state.pop(f"overwrite_{filename}", None)
        st.warning("O planejamento foi alterado. Gere novamente os documentos do Harness.")

    if st.button("Gerar documentos do Harness", type="primary"):
        try:
            st.session_state["harness_bundle"] = generator.generate_bundle(plan)
            st.success("Os 7 documentos do Harness foram gerados com sucesso.")
        except HarnessError as exc:
            st.error(str(exc))
            return

    bundle = st.session_state.get("harness_bundle")
    if bundle is None:
        st.info("Clique em **Gerar documentos do Harness** para iniciar a revisão.")
        return

    selected_file = st.selectbox(
        "Selecione um documento para revisar ou editar",
        options=list(HARNESS_FILENAMES),
    )
    doc = bundle.documents[selected_file]

    doc.selected = st.checkbox(
        f"Incluir `{doc.filename}` na exportação ZIP",
        value=doc.selected,
        key=f"select_{doc.filename}",
    )

    if doc.pending_items:
        st.warning("Pendências identificadas: " + " | ".join(doc.pending_items))

    edited_text = st.text_area(
        f"Conteúdo de {doc.filename}",
        value=doc.content,
        height=380,
        key=f"editor_{doc.filename}",
    )
    if edited_text != doc.content:
        generator.update_document_content(bundle, doc.filename, edited_text)

    confirm_overwrite = False
    if doc.edited_by_user:
        confirm_overwrite = st.checkbox(
            "Confirmar sobrescrita das edições manuais ao regenerar",
            key=f"overwrite_{doc.filename}",
        )

    if st.button(f"Regenerar {doc.filename}"):
        try:
            generator.regenerate_document(
                bundle, plan, doc.filename, confirm_overwrite=confirm_overwrite
            )
            st.session_state.pop(f"editor_{doc.filename}", None)
            st.success(f"`{doc.filename}` regenerado.")
            st.rerun()
        except HarnessError as exc:
            st.error(str(exc))

    st.divider()
    documents_fingerprint = bundle.documents_fingerprint()
    confirmation_key = (
        f"harness_review_confirmed_{bundle.source_plan_fingerprint}_{documents_fingerprint}"
    )
    bundle.reviewed_and_confirmed = st.checkbox(
        "Confirmo que revisei os documentos selecionados e autorizo a exportação",
        key=confirmation_key,
    )
    if bundle.reviewed_and_confirmed:
        bundle.reviewed_documents_fingerprint = documents_fingerprint

    if st.button("Exportar Harness (ZIP)", disabled=not bundle.reviewed_and_confirmed):
        try:
            out_dir = Path(settings.get("harness", {}).get("output_directory", "outputs/harness"))
            if not out_dir.is_absolute():
                out_dir = get_project_root() / out_dir
            zip_path = export_harness_zip(
                bundle,
                output_dir=out_dir,
                current_plan=plan,
            )
            st.success(f"Harness exportado em `{zip_path}`.")
            st.download_button(
                "Baixar ZIP do Harness",
                data=zip_path.read_bytes(),
                file_name=zip_path.name,
                mime="application/zip",
            )
        except HarnessError as exc:
            st.error(str(exc))
