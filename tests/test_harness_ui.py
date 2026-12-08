"""Functional Streamlit tests for Harness review and export state."""

from pathlib import Path
import zipfile

from streamlit.testing.v1 import AppTest

from deviabot.orchestration.planning_models import PlanningItem, ProjectPlan
from deviabot.ui.harness import render_harness_interface


def _confirmed_plan() -> ProjectPlan:
    return ProjectPlan(
        name="Projeto UI",
        description="Teste do fluxo Harness.",
        problem_statement="Validar revisão e exportação.",
        target_audience="Desenvolvedores",
        objectives=[PlanningItem("Exportar documentos", "user_provided")],
        functional_requirements=[PlanningItem("Gerar um ZIP selecionado", "user_provided")],
        constraints=[PlanningItem("Execução local", "user_provided")],
        technologies=[PlanningItem("Python", "user_provided")],
        stage="confirmed",
        confirmed_by_user=True,
    )


def _find(elements, label: str):
    return next(element for element in elements if element.label == label)


def _render(plan, output_dir) -> None:
    from deviabot.ui.harness import render_harness_interface

    render_harness_interface(
        plan,
        settings={"harness": {"output_directory": str(output_dir)}},
    )


def test_harness_review_ui_invalidates_and_reconfirms_before_export(tmp_path: Path):
    plan = _confirmed_plan()
    app = AppTest.from_function(_render, args=(plan, tmp_path)).run()

    _find(app.button, "Gerar documentos do Harness").click().run()
    bundle = app.session_state["harness_bundle"]
    document = bundle.documents["PROJECT_SPEC.md"]
    app.text_area[0].set_value("# Revisado manualmente").run()
    assert document.edited_by_user is True

    review_label = "Confirmo que revisei os documentos selecionados e autorizo a exportação"
    _find(app.checkbox, review_label).check().run()
    assert bundle.reviewed_and_confirmed is True

    app.text_area[0].set_value("# Nova edição após a revisão").run()
    assert bundle.reviewed_and_confirmed is False
    export_button = _find(app.button, "Exportar Harness (ZIP)")
    assert export_button.disabled is True

    _find(app.checkbox, "Confirmar sobrescrita das edições manuais ao regenerar").check().run()
    _find(app.button, "Regenerar PROJECT_SPEC.md").click().run()
    assert bundle.documents["PROJECT_SPEC.md"].edited_by_user is False
    assert "Nova edição após a revisão" not in bundle.documents["PROJECT_SPEC.md"].content
    assert bundle.reviewed_and_confirmed is False

    selection_label = "Incluir `PROJECT_SPEC.md` na exportação ZIP"
    _find(app.checkbox, selection_label).uncheck().run()
    assert bundle.documents["PROJECT_SPEC.md"].selected is False
    assert bundle.reviewed_and_confirmed is False
    assert _find(app.button, "Exportar Harness (ZIP)").disabled is True

    _find(app.checkbox, review_label).check().run()
    assert bundle.reviewed_and_confirmed is True
    _find(app.button, "Exportar Harness (ZIP)").click().run()

    archive = tmp_path / "projeto_ui_harness.zip"
    assert archive.exists()
    with zipfile.ZipFile(archive) as zip_file:
        assert "PROJECT_SPEC.md" not in zip_file.namelist()
        assert zip_file.namelist()
