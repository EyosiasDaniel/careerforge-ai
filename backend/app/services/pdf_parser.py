"""Extract text from text-based PDF resumes in memory."""
from dataclasses import dataclass

import pymupdf

MAX_PDF_BYTES = 5 * 1024 * 1024
MAX_PAGES = 20


@dataclass(frozen=True)
class ParsedResume:
    text: str
    pages: int


def parse_pdf(data: bytes) -> ParsedResume:
    if not data or len(data) > MAX_PDF_BYTES:
        raise ValueError("PDF must be nonempty and no larger than 5 MiB")
    if not data.startswith(b"%PDF-"):
        raise ValueError("Expected a PDF document")
    try:
        with pymupdf.open(stream=data, filetype="pdf") as document:
            if document.needs_pass:
                raise ValueError("Password-protected PDFs are not supported")
            if not 1 <= document.page_count <= MAX_PAGES:
                raise ValueError("PDF must contain between 1 and 20 pages")
            text = "\n".join(page.get_text(sort=True) for page in document).strip()
            if not text:
                raise ValueError("No extractable text; scanned PDFs require OCR")
            return ParsedResume(text=text, pages=document.page_count)
    except (pymupdf.FileDataError, RuntimeError) as exc:
        raise ValueError("Unable to read PDF document") from exc
