"""Page-preserving PDF validation and text extraction using PyMuPDF."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import fitz

MAX_FILE_BYTES = 50 * 1024 * 1024


class PDFProcessingError(Exception):
    """A safe, user-displayable PDF processing error."""


@dataclass(frozen=True)
class ExtractedPage:
    page_number: int
    text: str


@dataclass(frozen=True)
class PDFExtraction:
    title: str
    total_pages: int
    pages: tuple[ExtractedPage, ...]
    metadata: dict[str, str]

    @property
    def extracted_chars(self) -> int:
        return sum(len(page.text) for page in self.pages)


def extract_pdf(payload: bytes, filename: str) -> PDFExtraction:
    """Validate and extract a PDF while retaining one-based source page numbers."""
    if not filename.lower().endswith(".pdf"):
        raise PDFProcessingError("Only PDF files are supported.")
    if not payload:
        raise PDFProcessingError("The selected file is empty.")
    if len(payload) > MAX_FILE_BYTES:
        raise PDFProcessingError("The file exceeds the 50 MB upload limit.")
    if not payload.startswith(b"%PDF-"):
        raise PDFProcessingError("This file does not appear to be a valid PDF.")

    try:
        with fitz.open(stream=payload, filetype="pdf") as document:
            if document.needs_pass:
                raise PDFProcessingError("This PDF is password-protected. Remove its password and upload it again.")
            if document.page_count == 0:
                raise PDFProcessingError("This PDF contains no pages.")
            pages: list[ExtractedPage] = []
            for index, page in enumerate(document, start=1):
                text = page.get_text("text", sort=True).replace("\x00", "").strip()
                pages.append(ExtractedPage(page_number=index, text=text))
            metadata = {
                str(key): str(value).strip()
                for key, value in (document.metadata or {}).items()
                if value and str(value).strip()
            }
            title = metadata.get("title") or Path(filename).stem
            return PDFExtraction(title, document.page_count, tuple(pages), metadata)
    except PDFProcessingError:
        raise
    except (fitz.FileDataError, RuntimeError, ValueError) as exc:
        raise PDFProcessingError("The PDF could not be opened. It may be corrupted or use unsupported encryption.") from exc
