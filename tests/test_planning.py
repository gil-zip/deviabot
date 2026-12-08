"""Unit tests for Stage 5 progressive project planning."""

import json
import pytest

from deviabot.core.exceptions import PlanningError
from deviabot.core.models import GenerationResponse
from deviabot.generation.providers import LLMProvider
from deviabot.orchestration.planning_service import PlanningService


class _MockPlanningLLM(LLMProvider):
    """Returns scripted JSON responses for multi-turn planning tests."""

    def __init__(self, responses: list[dict]) -> None:
        self._responses = list(responses)
        self._idx = 0

    def generate(self, messages, temperature=None, max_tokens=None, **kwargs):
        payload = self._responses[self._idx]
        self._idx += 1
        return GenerationResponse(
            content=json.dumps(payload, ensure_ascii=False),
            model="mock-llm",
            provider="mock",
        )


def test_planning_progressive_extraction_gaps_and_no_repeated_questions():
    mock_llm = _MockPlanningLLM(
        [
            {
                "updates": {
                    "name": "EduRAG",
                    "description": "Assistente de estudos para TCC",
                    "target_audience": "Estudantes de graduação",
                    "objectives": [{"content": "Organizar referências", "status": "user_provided"}],
                },
                "next_question": "Quais funcionalidades principais você deseja?",
                "assistant_reply": "Ótima ideia! Quais funcionalidades principais você deseja?",
            },
            {
                "updates": {
                    "functional_requirements": [
                        {"content": "Buscar artigos por tema", "status": "user_provided"}
                    ],
                    "constraints": [{"content": "Execução local", "status": "user_provided"}],
                    "technologies": [
                        {"content": "Python + Streamlit", "status": "suggested"}
                    ],
                },
                "next_question": "Você confirma o uso de Python + Streamlit?",
                "assistant_reply": "Registrei os requisitos. Você confirma o uso de Python + Streamlit?",
            },
        ]
    )

    service = PlanningService(llm_provider=mock_llm)

    turn1 = service.process_message("Quero criar o EduRAG para estudantes organizarem TCC.")
    assert service.plan.name == "EduRAG"
    assert service.plan.confirmed_by_user is False
    assert "Requisitos funcionais essenciais" in turn1.gaps
    assert len(service.plan.asked_questions) == 1

    turn2 = service.process_message("Quero busca de artigos e que rode localmente.")
    assert turn2.gaps == []
    assert service.plan.stage == "review"
    assert service.plan.technologies[0].status == "suggested"
    assert service.plan.has_pending_suggestions() is True
    assert len(service.plan.asked_questions) == 2
    assert len(set(service.plan.asked_questions)) == 2


def test_planning_correction_and_explicit_confirmation():
    mock_llm = _MockPlanningLLM(
        [
            {
                "updates": {
                    "name": "AppX",
                    "problem_statement": "Automatizar triagem",
                    "target_audience": "Pesquisadores",
                    "objectives": [{"content": "Triagem rápida", "status": "user_provided"}],
                    "functional_requirements": [{"content": "Upload CSV", "status": "user_provided"}],
                    "constraints": [{"content": "Sem banco externo", "status": "user_provided"}],
                    "technologies": [{"content": "FastAPI", "status": "suggested"}],
                },
                "next_question": "Confirma FastAPI?",
                "assistant_reply": "Sugiro FastAPI. Confirma?",
            },
            {
                "updates": {
                    "technologies": [
                        {"content": "FastAPI", "status": "discarded"},
                        {"content": "Flask", "status": "confirmed"},
                    ]
                },
                "next_question": "Deseja confirmar o planejamento?",
                "assistant_reply": "Atualizado para Flask. Deseja confirmar o planejamento?",
            },
        ]
    )

    service = PlanningService(llm_provider=mock_llm)
    with pytest.raises(PlanningError):
        service.confirm_plan()

    service.process_message("Projeto AppX para pesquisadores fazerem triagem de CSV localmente.")
    service.process_message("Prefiro Flask em vez de FastAPI.")

    statuses = {t.content: t.status for t in service.plan.technologies}
    assert statuses["FastAPI"] == "discarded"
    assert statuses["Flask"] == "confirmed"

    confirmed = service.confirm_plan()
    assert confirmed.confirmed_by_user is True
    assert confirmed.stage == "confirmed"
    assert len(service.messages) == 4

    summary = confirmed.to_summary_markdown()
    assert "Flask" in summary
    assert "FastAPI" not in summary

    service.reset()
    assert service.messages == []
    assert service.plan.name == ""
    assert service.plan.confirmed_by_user is False


def test_essential_suggestions_block_confirmation_but_optional_suggestions_do_not():
    from deviabot.orchestration.planning_models import PlanningItem, ProjectPlan

    plan = ProjectPlan(
        problem_statement="Automatizar triagem",
        target_audience="Pesquisadores",
        objectives=[PlanningItem("Triagem rápida", "user_provided")],
        functional_requirements=[PlanningItem("Upload de arquivos CSV", "user_provided")],
        constraints=[PlanningItem("Sem banco externo", "user_provided")],
        technologies=[PlanningItem("Usar banco PostgreSQL", "suggested", essential=True)],
    )
    service = PlanningService(llm_provider=_MockPlanningLLM([]), plan=plan)

    with pytest.raises(PlanningError, match="sugestões essenciais"):
        service.confirm_plan()
    assert plan.technologies[0].status == "suggested"

    plan.technologies[0].essential = False
    plan.technologies.append(PlanningItem("Usar Redis", "pending_confirmation"))
    confirmed = service.confirm_plan()
    assert confirmed.confirmed_by_user is True
    assert plan.technologies[0].status == "suggested"
    assert plan.technologies[1].status == "pending_confirmation"


def test_changes_after_confirmation_require_confirmation_again():
    from deviabot.orchestration.planning_models import PlanningItem, ProjectPlan

    plan = ProjectPlan(
        description="Triagem de dados",
        target_audience="Pesquisadores",
        objectives=[PlanningItem("Triagem rápida", "user_provided")],
        functional_requirements=[PlanningItem("Upload de arquivos CSV", "user_provided")],
        constraints=[PlanningItem("Sem banco externo", "user_provided")],
        technologies=[PlanningItem("Python", "user_provided")],
    )
    llm = _MockPlanningLLM(
        [{"updates": {"description": "Triagem de dados científicos"}, "assistant_reply": "Atualizei a descrição."}]
    )
    service = PlanningService(llm_provider=llm, plan=plan)
    service.confirm_plan()

    service.process_message("A descrição correta é triagem de dados científicos.")

    assert service.plan.description == "Triagem de dados científicos"
    assert service.plan.confirmed_by_user is False
    assert service.plan.stage == "review"


def test_model_cannot_confirm_suggestion_without_explicit_user_acceptance():
    from deviabot.orchestration.planning_models import PlanningItem, ProjectPlan

    plan = ProjectPlan(
        description="Triagem de dados",
        target_audience="Pesquisadores",
        objectives=[PlanningItem("Triagem rápida", "user_provided")],
        functional_requirements=[PlanningItem("Upload de arquivos CSV", "user_provided")],
        constraints=[PlanningItem("Sem banco externo", "user_provided")],
        technologies=[PlanningItem("FastAPI", "suggested")],
    )
    llm = _MockPlanningLLM(
        [{
            "updates": {"technologies": [{"content": "FastAPI", "status": "confirmed"}]},
            "assistant_reply": "Atualizado.",
        }]
    )
    service = PlanningService(llm_provider=llm, plan=plan)

    service.process_message("Quero acrescentar uma observação sobre o prazo.")

    assert service.plan.technologies[0].status == "suggested"
