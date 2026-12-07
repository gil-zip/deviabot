"""ZIP exporter for reviewed and selected Harness documents."""

from pathlib import Path
import re
import zipfile

from deviabot.core.exceptions import HarnessError
from deviabot.harness.models import HARNESS_FILENAMES, HarnessBundle


def _safe_slug(name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip()).strip("_").lower()
    return slug or "projeto"


def export_harness_zip(
    bundle: HarnessBundle,
    output_dir: Path | str,
    require_review_confirmation: bool = True,
) -> Path:
    """Export selected Harness documents to a clean ZIP archive."""
    if require_review_confirmation and not bundle.reviewed_and_confirmed:
        raise HarnessError(
            "Confirme a revisão dos documentos antes de exportar o Harness."
        )

    selected = bundle.selected_documents()
    if not selected:
        raise HarnessError("Selecione ao menos um documento para exportação.")

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    zip_path = out_path / f"{_safe_slug(bundle.project_name)}_harness.zip"

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for doc in selected:
            if doc.filename not in HARNESS_FILENAMES:
                raise HarnessError(f"Nome de arquivo não permitido na exportação: {doc.filename}")
            zf.writestr(doc.filename, doc.content)

    return zip_path
