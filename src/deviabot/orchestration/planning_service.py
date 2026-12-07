"""Progressive project planning orchestration service decoupled from UI."""

from dataclasses import dataclass, field
import json
import re
from typing import Any

from deviabot.core.exceptions import PlanningError
from deviabot.core.models import ChatMessage
from deviabot.generation.providers import LLMProvider
from deviabot.orchestration.planning_models import PlanningItem, ProjectPlan

PLANNING_SYSTEM_PROMPT = """Você é o DevIABot atuando como orientador técnico de planejamento de projetos.
Seu papel é conduzir o usuário de forma progressiva para estruturar um projeto de software ou IA.

Regras obrigatórias:
1. Analise a mensagem do usuário e o estado atual do planejamento em JSON.
2. Extraia apenas informações explicitamente fornecidas pelo usuário (status "user_provided") ou correções solicitadas.
3. Quando quiser propor uma tecnologia, arquitetura ou risco não decidido pelo usuário, marque com status "suggested" — NUNCA marque sugestões do modelo como "confirmed" ou "user_provided".
4. Identifique lacunas relevantes e formule NO MÁXIMO UMA pergunta objetiva e contextualizada, evitando repetir perguntas já presentes em "asked_questions".
5. Se não houver lacunas essenciais, apresente um resumo claro e peça confirmação explícita do usuário.
6. Responda EXCLUSIVAMENTE em JSON válido com o seguinte formato:
{
  "updates": {
    "name": "string opcional",
    "description": "string opcional",
    "problem_statement": "string opcional",
    "target_audience": "string opcional",
    "objectives": [{"content": "...", "status": "user_provided|suggested|confirmed|discarded"}],
    "functional_requirements": [{"content": "...", "status": "..."}],
    "non_functional_requirements": [{"content": "...", "status": "..."}],
    "scope_in": [{"content": "...", "status": "..."}],
    "scope_out": [{"content": "...", "status": "..."}],
    "constraints": [{"content": "...", "status": "..."}],
    "architecture_decisions": [{"content": "...", "status": "..."}],
    "technologies": [{"content": "...", "status": "..."}],
    "risks": [{"content": "...", "status": "..."}]
  },
  "next_question": "pergunta objetiva ou pedido de confirmação",
  "assistant_reply": "resposta conversacional clara em português para o usuário"
}"""


def _extract_json_payload(raw_text: str) -> dict[str, Any]:
    """Parse JSON from LLM output, stripping optional markdown fences."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise PlanningError(f"Invalid JSON returned by planning LLM: {exc}") from exc
    if not isinstance(parsed, dict):
        raise PlanningError("Planning LLM response must be a JSON object.")
    return parsed


@dataclass
class PlanningTurnOutcome:
    """Result of a single planning conversation turn."""

    assistant_reply: str
    next_question: str
    gaps: list[str] = field(default_factory=list)
    error_message: str | None = None


@dataclass
class PlanningService:
    """Orchestrates progressive project planning and state updates."""

    llm_provider: LLMProvider
    plan: ProjectPlan = field(default_factory=ProjectPlan)
    messages: list[ChatMessage] = field(default_factory=list)
    temperature: float = 0.2
    max_tokens: int = 1500

    def reset(self) -> None:
        """Start a fresh project plan and conversation."""
        self.plan = ProjectPlan()
        self.messages.clear()

    def confirm_plan(self) -> ProjectPlan:
        """Explicitly confirm the current plan after user review."""
        gaps = self.plan.identify_gaps()
        if gaps:
            raise PlanningError(
                "Não é possível confirmar o planejamento com lacunas essenciais pendentes: "
                + ", ".join(gaps)
            )
        self.plan.confirmed_by_user = True
        self.plan.stage = "confirmed"
        return self.plan

    def process_message(self, user_input: str) -> PlanningTurnOutcome:
        """Process a user message, update ProjectPlan, and return the next prompt."""
        cleaned = user_input.strip()
        if not cleaned:
            raise PlanningError("A mensagem de planejamento não pode estar vazia.")

        self.messages.append(ChatMessage(role="user", content=cleaned))

        prompt_payload = (
            f"Estado atual do projeto:\n{json.dumps(self.plan.to_dict(), ensure_ascii=False)}\n\n"
            f"Nova mensagem do usuário:\n{cleaned}"
        )
        llm_messages = [
            {"role": "system", "content": PLANNING_SYSTEM_PROMPT},
            {"role": "user", "content": prompt_payload},
        ]

        try:
            response = self.llm_provider.generate(
                messages=llm_messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
            payload = _extract_json_payload(response.content)
        except Exception as exc:
            err = f"Não foi possível processar a etapa de planejamento: {exc}"
            self.messages.append(ChatMessage(role="assistant", content=err))
            return PlanningTurnOutcome(
                assistant_reply=err,
                next_question="",
                gaps=self.plan.identify_gaps(),
                error_message=err,
            )

        updates = payload.get("updates") or {}
        self._apply_updates(updates)

        gaps = self.plan.identify_gaps()
        self.plan.open_gaps = gaps
        if not gaps and self.plan.stage in ("discovery", "requirements", "architecture"):
            self.plan.stage = "review"
        elif self.plan.functional_requirements and self.plan.stage == "discovery":
            self.plan.stage = "requirements"

        next_question = str(payload.get("next_question") or "").strip()
        if next_question and next_question not in self.plan.asked_questions:
            self.plan.asked_questions.append(next_question)

        reply = str(payload.get("assistant_reply") or next_question).strip()
        self.messages.append(ChatMessage(role="assistant", content=reply))

        return PlanningTurnOutcome(
            assistant_reply=reply,
            next_question=next_question,
            gaps=gaps,
        )

    def _apply_updates(self, updates: dict[str, Any]) -> None:
        for scalar_field in ("name", "description", "problem_statement", "target_audience"):
            val = updates.get(scalar_field)
            if isinstance(val, str) and val.strip():
                setattr(self.plan, scalar_field, val.strip())

        list_fields = (
            "objectives",
            "functional_requirements",
            "non_functional_requirements",
            "scope_in",
            "scope_out",
            "constraints",
            "architecture_decisions",
            "technologies",
            "risks",
        )
        for field_name in list_fields:
            raw_items = updates.get(field_name)
            if not isinstance(raw_items, list):
                continue
            target_list: list[PlanningItem] = getattr(self.plan, field_name)
            existing_by_content = {item.content.lower(): item for item in target_list}
            for entry in raw_items:
                if not isinstance(entry, dict):
                    continue
                content = str(entry.get("content") or "").strip()
                if not content:
                    continue
                status = str(entry.get("status") or "user_provided")
                if status not in (
                    "user_provided",
                    "suggested",
                    "confirmed",
                    "pending_confirmation",
                    "discarded",
                ):
                    status = "user_provided"
                rationale = str(entry.get("rationale") or "").strip()
                key = content.lower()
                if key in existing_by_content:
                    existing_by_content[key].status = status  # type: ignore[assignment]
                    if rationale:
                        existing_by_content[key].rationale = rationale
                else:
                    target_list.append(
                        PlanningItem(content=content, status=status, rationale=rationale)  # type: ignore[arg-type]
                    )
