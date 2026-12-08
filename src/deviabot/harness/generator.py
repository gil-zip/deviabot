"""Harness document generator with individual regeneration and edit preservation."""

from deviabot.core.exceptions import HarnessError
from deviabot.harness.models import (
    HARNESS_FILENAMES,
    HarnessBundle,
    HarnessDocument,
    plan_fingerprint,
    validate_confirmed_plan,
)
from deviabot.harness.templates import TEMPLATE_RENDERERS
from deviabot.orchestration.planning_models import ProjectPlan


class HarnessGenerator:
    """Generates and updates Harness artifacts from a confirmed ProjectPlan."""

    def generate_bundle(self, plan: ProjectPlan) -> HarnessBundle:
        """Generate all seven Harness documents from a confirmed plan."""
        validate_confirmed_plan(plan)
        documents: dict[str, HarnessDocument] = {}
        for filename in HARNESS_FILENAMES:
            title, renderer = TEMPLATE_RENDERERS[filename]
            content, pending = renderer(plan)
            documents[filename] = HarnessDocument(
                filename=filename,
                title=title,
                content=content,
                selected=True,
                edited_by_user=False,
                pending_items=pending,
            )
        return HarnessBundle(
            project_name=plan.name or "projeto",
            documents=documents,
            reviewed_and_confirmed=False,
            source_plan_fingerprint=plan_fingerprint(plan),
        )

    def update_document_content(
        self,
        bundle: HarnessBundle,
        filename: str,
        new_content: str,
    ) -> HarnessDocument:
        """Apply manual user edits to a single document without affecting others."""
        if filename not in bundle.documents:
            raise HarnessError(f"Documento não encontrado no bundle: {filename}")
        doc = bundle.documents[filename]
        if new_content != doc.content:
            doc.content = new_content
            doc.edited_by_user = True
            bundle.reviewed_and_confirmed = False
            bundle.reviewed_documents_fingerprint = ""
        return doc

    def regenerate_document(
        self,
        bundle: HarnessBundle,
        plan: ProjectPlan,
        filename: str,
        confirm_overwrite: bool = False,
    ) -> HarnessDocument:
        """Regenerate a single document, protecting manual edits unless confirmed."""
        validate_confirmed_plan(plan)
        if bundle.source_plan_fingerprint != plan_fingerprint(plan):
            bundle.invalidated = True
            bundle.reviewed_and_confirmed = False
            raise HarnessError("O planejamento mudou. Gere um novo bundle antes de regenerar documentos.")
        if filename not in bundle.documents or filename not in TEMPLATE_RENDERERS:
            raise HarnessError(f"Documento inválido para regeneração: {filename}")

        existing = bundle.documents[filename]
        if existing.edited_by_user and not confirm_overwrite:
            raise HarnessError(
                f"O documento '{filename}' possui edições manuais. "
                "Confirme a sobrescrita para regenerá-lo."
            )

        title, renderer = TEMPLATE_RENDERERS[filename]
        content, pending = renderer(plan)
        updated = HarnessDocument(
            filename=filename,
            title=title,
            content=content,
            selected=existing.selected,
            edited_by_user=False,
            pending_items=pending,
        )
        bundle.documents[filename] = updated
        bundle.reviewed_and_confirmed = False
        bundle.reviewed_documents_fingerprint = ""
        return updated
