"""PDF → per-page text with PyMuPDF. Docling/Unstructured slot in here for
tables and scanned PDFs (milestone 2+)."""

import hashlib

import fitz  # PyMuPDF

from app.ingestion.chunking import PageText


def content_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_pdf(data: bytes) -> tuple[str | None, list[PageText]]:
    """Returns (title, pages). Raises ValueError for unreadable or empty PDFs."""
    try:
        doc = fitz.open(stream=data, filetype="pdf")
    except Exception as exc:  # PyMuPDF raises several types for broken files
        raise ValueError(f"cannot open PDF: {exc}") from exc
    with doc:
        pages = [PageText(i + 1, p.get_text("text")) for i, p in enumerate(doc)]
        title = (doc.metadata or {}).get("title") or None
    if not any(p.text.strip() for p in pages):
        raise ValueError("PDF has no extractable text (scanned? needs OCR)")
    return title, pages
