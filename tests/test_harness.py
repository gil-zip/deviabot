"""Unit tests for Stage 6 Harness generation, review, and ZIP export."""

from pathlib import Path
import zipfile

import pytest

from deviabot.core.exceptions import HarnessError
from deviabot.harness.exporter import export_harness_zip
from deviabot.harness.generator import HarnessGenerator
from deviabot.harness.models import HARNESS_FILENAMES
from deviabot.orchestration.planning_models import PlanningItem, ProjectPlan


def _confirmed_plan() -> ProjectPlan:
    return ProjectPlan(
        name="PesquisaRAG",
        description="Assistente para revisão bibliográfica.",
        problem_statement="Dificuldade em sintetizar artigos PDF.",
        target_audience="Estudantes de pós-graduação",
        objectives=[PlanningItem("Acelerar revisão de literatura", "confirmed")],
        functional_requirements=[
            PlanningItem("Indexar artigos PDF locais", "confirmed"),
            PlanningItem("Responder perguntas com citações", "user_provided"),
        ],
        constraints=[PlanningItem("Execução 100% local", "confirmed")],
        technologies=[PlanningItem("Python + Streamlit", "suggested")],
        stage="confirmed",
        confirmed_by_user=True,
    )


def test_harness_blocks_unconfirmed_plan():
    plan = _confirmed_plan()
    plan.confirmed_by_user = False
    plan.stage = "review"

    generator = HarnessGenerator()
    with pytest.raises(HarnessError, match="explicitamente confirmado"):
        generator.generate_bundle(plan)


def test_harness_generates_seven_documents_with_traceability_and_pending():
    plan = _confirmed_plan()
    generator = HarnessGenerator()
    bundle = generator.generate_bundle(plan)

    assert tuple(bundle.documents.keys()) == HARNESS_FILENAMES

    req_doc = bundle.documents["REQUIREMENTS.md"].content
    ac_doc = bundle.documents["ACCEPTANCE_CRITERIA.md"].content
    assert "RF-01" in req_doc
    assert "RF-02" in req_doc
    assert "| AC-01 | RF-01 |" in ac_doc
    assert "| AC-02 | RF-02 |" in ac_doc

    # Missing non-functional requirements must be flagged as pending, not invented
    assert "Pendência" in req_doc
    assert bundle.documents["REQUIREMENTS.md"].pending_items


def test_harness_manual_edit_protection_and_individual_regeneration():
    plan = _confirmed_plan()
    generator = HarnessGenerator()
    bundle = generator.generate_bundle(plan)

    generator.update_document_content(bundle, "AGENTS.md", "# AGENTS customizado")
    generator.update_document_content(bundle, "PROJECT_SPEC.md", "# SPEC customizada")

    with pytest.raises(HarnessError, match="edições manuais"):
        generator.regenerate_document(bundle, plan, "AGENTS.md", confirm_overwrite=False)

    regenerated = generator.regenerate_document(
        bundle, plan, "AGENTS.md", confirm_overwrite=True
    )
    assert regenerated.edited_by_user is False
    assert "# AGENTS.md — PesquisaRAG" in regenerated.content
    # Other manually edited documents remain untouched
    assert bundle.documents["PROJECT_SPEC.md"].content == "# SPEC customizada"
    assert bundle.documents["PROJECT_SPEC.md"].edited_by_user is True


def test_harness_zip_export_respects_selection_and_review(tmp_path: Path):
    plan = _confirmed_plan()
    generator = HarnessGenerator()
    bundle = generator.generate_bundle(plan)

    with pytest.raises(HarnessError, match="Confirme a revisão"):
        export_harness_zip(bundle, output_dir=tmp_path, require_review_confirmation=True)

    bundle.documents["IMPLEMENTATION_PLAN.md"].selected = False
    bundle.reviewed_and_confirmed = True

    zip_path = export_harness_zip(bundle, output_dir=tmp_path, require_review_confirmation=True)
    assert zip_path.exists()

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = set(zf.namelist())
        assert len(names) == 6
        assert "IMPLEMENTATION_PLAN.md" not in names
        assert "PROJECT_SPEC.md" in names
        assert "PesquisaRAG" in zf.read("PROJECT_SPEC.md").decode("utf-8")
