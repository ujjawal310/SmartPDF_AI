"""Safe local storage and SQLite registration for uploaded PDFs."""

from __future__ import annotations

import hashlib
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from backend.pdf_processor import PDFProcessingError, extract_pdf
from database.db import DATA_DIR, get_connection

UPLOAD_DIR = DATA_DIR / "uploaded_pdfs"


def _safe_filename(filename: str) -> str:
    name = Path(filename).name
    name = re.sub(r"[^A-Za-z0-9._ -]", "_", name).strip(" .")
    return name[:160] or "document.pdf"


def process_upload(filename: str, payload: bytes) -> tuple[str, str]:
    """Extract a PDF and atomically register it; duplicate content is rejected."""
    extraction = extract_pdf(payload, filename)
    digest = hashlib.sha256(payload).hexdigest()
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    document_id = uuid.uuid4().hex
    stored_path = UPLOAD_DIR / f"{document_id}_{_safe_filename(filename)}"
    stored_path.write_bytes(payload)
    try:
        with get_connection() as connection:
            connection.execute(
                """INSERT INTO documents
                (id, filename, stored_path, sha256, uploaded_at, total_pages, extracted_chars, processing_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (document_id, _safe_filename(filename), str(stored_path), digest,
                 datetime.now(timezone.utc).isoformat(), extraction.total_pages,
                 extraction.extracted_chars, "processed" if extraction.extracted_chars else "needs_ocr"),
            )
            connection.executemany(
                "INSERT INTO document_pages (document_id, page_number, text) VALUES (?, ?, ?)",
                [(document_id, page.page_number, page.text) for page in extraction.pages],
            )
    except Exception as exc:
        stored_path.unlink(missing_ok=True)
        if "UNIQUE constraint failed: documents.sha256" in str(exc):
            raise PDFProcessingError("This exact PDF has already been uploaded.") from exc
        raise
    return document_id, extraction.title


def remove_document(document: dict) -> None:
    """Delete a stored PDF and its cascading metadata/page text."""
    path = Path(document["stored_path"]).resolve()
    root = UPLOAD_DIR.resolve()
    if path.parent != root:
        raise ValueError("Refusing to delete a file outside the upload directory.")
    path.unlink(missing_ok=True)
    with get_connection() as connection:
        connection.execute("DELETE FROM documents WHERE id = ?", (document["id"],))
