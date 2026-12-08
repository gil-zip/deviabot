"""Loading and structural validation for human-curated evaluation cases."""

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

from deviabot.core.exceptions import EvaluationError


@dataclass(frozen=True)
class EvaluationDataset:
    """Validated main and negative cases with a content fingerprint."""

    schema_version: str
    main_cases: list[dict[str, Any]]
    negative_cases: list[dict[str, Any]]
    fingerprint: str
    path: Path


def load_evaluation_dataset(
    dataset_path: Path | str,
    schema_path: Path | str,
) -> EvaluationDataset:
    """Load JSON and validate it against the repository's JSON Schema."""
    source = Path(dataset_path)
    schema_file = Path(schema_path)
    if not source.is_file():
        raise EvaluationError(f"Dataset de avaliação não encontrado: {source}")
    if not schema_file.is_file():
        raise EvaluationError(f"Schema do dataset não encontrado: {schema_file}")

    try:
        data = json.loads(source.read_text(encoding="utf-8"))
        schema = json.loads(schema_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise EvaluationError(f"Não foi possível ler dataset/schema JSON: {exc}") from exc

    try:
        from jsonschema import Draft202012Validator

        errors = sorted(
            Draft202012Validator(schema).iter_errors(data),
            key=lambda error: list(map(str, error.absolute_path)),
        )
    except ImportError as exc:
        raise EvaluationError("A dependência jsonschema é necessária para validar o dataset.") from exc
    except Exception as exc:
        raise EvaluationError(f"Não foi possível validar o schema do dataset: {exc}") from exc

    if errors:
        first = errors[0]
        location = ".".join(str(part) for part in first.absolute_path) or "raiz"
        raise EvaluationError(f"Dataset inválido em '{location}': {first.message}")

    all_ids = [case["id"] for case in data["main_cases"] + data["negative_cases"]]
    if len(all_ids) != len(set(all_ids)):
        raise EvaluationError("O dataset contém identificadores duplicados.")

    canonical = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    fingerprint = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return EvaluationDataset(
        schema_version=data["schema_version"],
        main_cases=data["main_cases"],
        negative_cases=data["negative_cases"],
        fingerprint=fingerprint,
        path=source.resolve(),
    )


def validate_source_documents(
    dataset: EvaluationDataset,
    documents_directory: Path | str,
) -> None:
    """Check source PDFs and page references against the real local corpus."""
    root = Path(documents_directory)
    if not root.is_dir():
        raise EvaluationError(f"Diretório de documentos do corpus não encontrado: {root}")

    pdfs = list(root.rglob("*.pdf"))
    by_relative = {path.relative_to(root).as_posix().casefold(): path for path in pdfs}
    by_name: dict[str, list[Path]] = {}
    for path in pdfs:
        by_name.setdefault(path.name.casefold(), []).append(path)

    try:
        import fitz
    except ImportError as exc:
        raise EvaluationError("PyMuPDF é necessário para verificar páginas de referência.") from exc

    for case in dataset.main_cases:
        resolved_sources: list[tuple[str, Path]] = []
        for source_name in case["source_documents"]:
            normalized = source_name.replace("\\", "/").strip("/").casefold()
            resolved = by_relative.get(normalized)
            if resolved is None:
                matches = by_name.get(Path(normalized).name, [])
                if len(matches) == 1:
                    resolved = matches[0]
                elif len(matches) > 1:
                    raise EvaluationError(
                        f"{case['id']}: documento de origem ambíguo no corpus: {source_name}"
                    )
            if resolved is None:
                raise EvaluationError(
                    f"{case['id']}: documento de origem não existe no corpus: {source_name}"
                )
            resolved_sources.append((source_name, resolved))

        page_counts: list[tuple[str, int]] = []
        for source_name, resolved in resolved_sources:
            try:
                with fitz.open(resolved) as pdf:
                    page_count = pdf.page_count
            except Exception as exc:
                raise EvaluationError(f"Não foi possível ler o PDF {resolved}: {exc}") from exc
            page_counts.append((source_name, page_count))

        # The current schema stores source documents and pages as separate
        # arrays, so it cannot map an individual page to a particular PDF.
        # Accept a page if it exists in at least one cited source document.
        largest_source = max(page_counts, key=lambda item: item[1])
        invalid_pages = [page for page in case["source_pages"] if page > largest_source[1]]
        if invalid_pages:
            raise EvaluationError(
                f"{case['id']}: páginas {invalid_pages} excedem o total de "
                f"{largest_source[1]} em todos os documentos de origem."
            )
