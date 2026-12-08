"""Data models and validation for Harness document generation and export."""

from dataclasses import dataclass, field
import hashlib
import json

from deviabot.core.exceptions import HarnessError
from deviabot.orchestration.planning_models import ProjectPlan

HARNESS_FILENAMES: tuple[str, ...] = (
    "PROJECT_SPEC.md",
    "REQUIREMENTS.md",
    "ARCHITECTURE.md",
    "ACCEPTANCE_CRITERIA.md",
    "AGENTS.md",
    "BOOTSTRAP_PROMPT.md",
    "IMPLEMENTATION_PLAN.md",
)


@dataclass
class HarnessDocument:
    """Represents a single generated Harness artifact with review state."""

    filename: str
    title: str
    content: str
    selected: bool = True
    edited_by_user: bool = False
    pending_items: list[str] = field(default_factory=list)


@dataclass
class HarnessBundle:
    """Collection of generated Harness documents for a confirmed project."""

    project_name: str
    documents: dict[str, HarnessDocument] = field(default_factory=dict)
    reviewed_and_confirmed: bool = False
    source_plan_fingerprint: str = ""
    reviewed_documents_fingerprint: str = ""
    invalidated: bool = False

    def selected_documents(self) -> list[HarnessDocument]:
        """Return only documents selected for export."""
        return [doc for doc in self.documents.values() if doc.selected]

    def documents_fingerprint(self) -> str:
        payload = [
            (name, doc.content, doc.selected)
            for name, doc in sorted(self.documents.items())
        ]
        encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def plan_fingerprint(plan: ProjectPlan) -> str:
    """Return a stable fingerprint of all plan data relevant to Harness output."""
    encoded = json.dumps(plan.to_dict(), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def validate_confirmed_plan(plan: ProjectPlan) -> None:
    """Ensure the ProjectPlan is explicitly confirmed before Harness generation."""
    if not isinstance(plan, ProjectPlan):
        raise HarnessError("Planejamento inválido para geração de Harness.")
    if not plan.confirmed_by_user or plan.stage != "confirmed":
        raise HarnessError(
            "A geração do Harness exige um planejamento explicitamente confirmado pelo usuário."
        )
    gaps = plan.identify_gaps()
    if gaps:
        raise HarnessError(
            "O planejamento possui lacunas essenciais pendentes: " + ", ".join(gaps)
        )
