"""PDF discovery, text extraction, and normalization using PyMuPDF."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re
import unicodedata

import pymupdf

from deviabot.core.exceptions import IngestionError


@dataclass(frozen=True)
class ExtractedPage:
    """Text extracted from a single PDF page."""

    page_number: int
    raw_text: str
    normalized_text: str


@dataclass(frozen=True)
class ExtractedDocument:
    """Extracted document metadata and per-page textual content."""

    document_id: str
    filename: str
    source_path: str
    file_hash: str
    page_count: int
    ingested_at: str
    title: str | None
    pages: list[ExtractedPage] = field(default_factory=list)
    status: str = "extracted"
    error_message: str | None = None


def compute_file_hash(file_path: Path) -> str:
    """Compute SHA-256 hash of a file."""
    sha256 = hashlib.sha256()
    with file_path.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            sha256.update(block)
    return sha256.hexdigest()


def build_document_id(source_path: str) -> str:
    """Generate a stable document identifier from its relative path."""
    normalized = source_path.replace("\\", "/").strip("/")
    digest = hashlib.sha1(normalized.encode("utf-8")).hexdigest()[:12]
    stem = Path(normalized).stem
    safe_stem = re.sub(r"[^a-zA-Z0-9_-]+", "_", stem).strip("_").lower()
    return f"{safe_stem}_{digest}" if safe_stem else f"doc_{digest}"


def normalize_text(text: str) -> str:
    """Normalize extracted PDF text while preserving meaning and structure."""
    if not text:
        return ""

    # Normalize unicode compatibility characters and remove control chars except \n and \t.
    cleaned = unicodedata.normalize("NFKC", text)
    cleaned = "".join(
        ch for ch in cleaned if ch in ("\n", "\t") or unicodedata.category(ch)[0] != "C"
    )
    # Fix line-break hyphenation (e.g., "desenvol-\nvimento" -> "desenvolvimento").
    cleaned = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", cleaned)
    # Collapse excessive horizontal whitespace while keeping paragraph breaks.
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    lines = [line.strip() for line in cleaned.splitlines()]
    return "\n".join(lines).strip()


def discover_pdfs(documents_dir: Path, recursive: bool = True) -> list[Path]:
    """Discover PDF files inside the configured documents directory only."""
    if not documents_dir.exists():
        raise IngestionError(f"Documents directory not found: {documents_dir}")

    pattern = "**/*.pdf" if recursive else "*.pdf"
    pdfs = [p for p in documents_dir.glob(pattern) if p.is_file()]
    return sorted(pdfs)


def extract_pdf(
    pdf_path: Path,
    base_dir: Path,
    min_usable_chars: int = 20,
) -> ExtractedDocument:
    """Extract text page by page from a PDF without performing OCR."""
    if not pdf_path.exists():
        raise IngestionError(f"PDF file not found: {pdf_path}")

    rel_path = pdf_path.relative_to(base_dir).as_posix()
    doc_id = build_document_id(rel_path)
    file_hash = compute_file_hash(pdf_path)
    ingested_at = datetime.now(timezone.utc).isoformat()

    try:
        with pymupdf.open(pdf_path) as doc:
            page_count = len(doc)
            title = (doc.metadata or {}).get("title") or None
            if title:
                title = title.strip() or None

            pages: list[ExtractedPage] = []
            total_chars = 0
            for idx, page in enumerate(doc, start=1):
                raw = page.get_text("text") or ""
                norm = normalize_text(raw)
                total_chars += len(norm)
                if norm:
                    pages.append(
                        ExtractedPage(
                            page_number=idx,
                            raw_text=raw,
                            normalized_text=norm,
                        )
                    )
    except Exception as exc:
        return ExtractedDocument(
            document_id=doc_id,
            filename=pdf_path.name,
            source_path=rel_path,
            file_hash=file_hash,
            page_count=0,
            ingested_at=ingested_at,
            title=None,
            pages=[],
            status="error",
            error_message=str(exc),
        )

    if total_chars < min_usable_chars or not pages:
        return ExtractedDocument(
            document_id=doc_id,
            filename=pdf_path.name,
            source_path=rel_path,
            file_hash=file_hash,
            page_count=page_count,
            ingested_at=ingested_at,
            title=title,
            pages=[],
            status="no_extractable_text",
            error_message="Document has no usable extractable text (OCR is out of scope).",
        )

    return ExtractedDocument(
        document_id=doc_id,
        filename=pdf_path.name,
        source_path=rel_path,
        file_hash=file_hash,
        page_count=page_count,
        ingested_at=ingested_at,
        title=title,
        pages=pages,
        status="extracted",
    )
