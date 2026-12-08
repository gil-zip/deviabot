"""Structured project planning data models independent of the UI."""

from dataclasses import dataclass, field
from typing import Any, Literal

ItemStatus = Literal[
    "user_provided",
    "suggested",
    "confirmed",
    "pending_confirmation",
    "discarded",
]

PlanningStage = Literal[
    "discovery",
    "requirements",
    "architecture",
    "review",
    "confirmed",
]


@dataclass
class PlanningItem:
    """Single requirement, decision, constraint, or risk with provenance status."""

    content: str
    status: ItemStatus = "user_provided"
    rationale: str = ""
    essential: bool = False


@dataclass
class ProjectPlan:
    """Structured representation of a software/AI project under planning."""

    name: str = ""
    description: str = ""
    problem_statement: str = ""
    target_audience: str = ""
    objectives: list[PlanningItem] = field(default_factory=list)
    functional_requirements: list[PlanningItem] = field(default_factory=list)
    non_functional_requirements: list[PlanningItem] = field(default_factory=list)
    scope_in: list[PlanningItem] = field(default_factory=list)
    scope_out: list[PlanningItem] = field(default_factory=list)
    constraints: list[PlanningItem] = field(default_factory=list)
    architecture_decisions: list[PlanningItem] = field(default_factory=list)
    technologies: list[PlanningItem] = field(default_factory=list)
    risks: list[PlanningItem] = field(default_factory=list)
    open_gaps: list[str] = field(default_factory=list)
    asked_questions: list[str] = field(default_factory=list)
    stage: PlanningStage = "discovery"
    confirmed_by_user: bool = False

    def identify_gaps(self) -> list[str]:
        """Return essential missing information in the current project plan."""
        gaps: list[str] = []
        if not self.problem_statement and not self.description:
            gaps.append("Problema ou descrição inicial do projeto")
        if not self.target_audience:
            gaps.append("Público-alvo ou usuários principais")
        if not self.objectives:
            gaps.append("Objetivos principais do projeto")
        if not self.functional_requirements:
            gaps.append("Requisitos funcionais essenciais")
        if not self.constraints:
            gaps.append("Restrições técnicas, de prazo ou de ambiente")
        if not self.architecture_decisions and not self.technologies:
            gaps.append("Arquitetura ou tecnologias previstas")
        return gaps

    def has_pending_suggestions(self) -> bool:
        """Check if any suggestions are awaiting user confirmation."""
        collections = (
            self.objectives,
            self.functional_requirements,
            self.non_functional_requirements,
            self.scope_in,
            self.scope_out,
            self.constraints,
            self.architecture_decisions,
            self.technologies,
            self.risks,
        )
        return any(
            item.status in ("suggested", "pending_confirmation")
            for col in collections
            for item in col
        )

    def essential_pending_suggestions(self) -> list[str]:
        """Return essential suggestions that must be resolved before confirmation."""
        collections = (
            self.objectives,
            self.functional_requirements,
            self.non_functional_requirements,
            self.scope_in,
            self.scope_out,
            self.constraints,
            self.architecture_decisions,
            self.technologies,
            self.risks,
        )
        return [
            item.content
            for collection in collections
            for item in collection
            if item.essential and item.status in ("suggested", "pending_confirmation")
        ]

    def to_summary_markdown(self) -> str:
        """Render a structured markdown summary distinguishing confirmed vs suggested items."""
        lines = [f"### Projeto: {self.name or '(sem nome definido)'}"]
        lines.append(f"**Estágio:** `{self.stage}` | **Confirmado:** `{self.confirmed_by_user}`")
        if self.description:
            lines.append(f"**Descrição:** {self.description}")
        if self.problem_statement:
            lines.append(f"**Problema:** {self.problem_statement}")
        if self.target_audience:
            lines.append(f"**Público-alvo:** {self.target_audience}")

        sections = [
            ("Objetivos", self.objectives),
            ("Requisitos Funcionais", self.functional_requirements),
            ("Requisitos Não Funcionais", self.non_functional_requirements),
            ("Escopo (Incluído)", self.scope_in),
            ("Fora de Escopo", self.scope_out),
            ("Restrições", self.constraints),
            ("Decisões de Arquitetura", self.architecture_decisions),
            ("Tecnologias", self.technologies),
            ("Riscos", self.risks),
        ]
        for title, items in sections:
            active = [i for i in items if i.status != "discarded"]
            if active:
                lines.append(f"\n**{title}:**")
                for item in active:
                    importance = ", essencial" if item.essential else ", opcional"
                    lines.append(f"- [{item.status}{importance}] {item.content}")

        gaps = self.open_gaps or self.identify_gaps()
        if gaps:
            lines.append("\n**Lacunas identificadas:**")
            for gap in gaps:
                lines.append(f"- {gap}")

        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        """Serialize plan into a plain dictionary."""
        def _ser(items: list[PlanningItem]) -> list[dict[str, str]]:
            return [
                {
                    "content": i.content,
                    "status": i.status,
                    "rationale": i.rationale,
                    "essential": i.essential,
                }
                for i in items
            ]

        return {
            "name": self.name,
            "description": self.description,
            "problem_statement": self.problem_statement,
            "target_audience": self.target_audience,
            "objectives": _ser(self.objectives),
            "functional_requirements": _ser(self.functional_requirements),
            "non_functional_requirements": _ser(self.non_functional_requirements),
            "scope_in": _ser(self.scope_in),
            "scope_out": _ser(self.scope_out),
            "constraints": _ser(self.constraints),
            "architecture_decisions": _ser(self.architecture_decisions),
            "technologies": _ser(self.technologies),
            "risks": _ser(self.risks),
            "open_gaps": list(self.open_gaps),
            "asked_questions": list(self.asked_questions),
            "stage": self.stage,
            "confirmed_by_user": self.confirmed_by_user,
        }
