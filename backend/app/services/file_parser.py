from pathlib import Path
from typing import Any

from docx import Document as DocxDocument
from pypdf import PdfReader

from app.services.ocr_service import ocr_image, ocr_pdf
from app.utils.text_cleaner import normalize_whitespace

IMAGE_MIME_PREFIX = "image/"
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
PDF_MIME = "application/pdf"
TEXT_MIME = "text/plain"


def text_quality_score(text: str) -> float:
    if not text:
        return 0.0
    chars = len(text)
    words = len(text.split())
    alnum = sum(1 for c in text if c.isalnum())
    return (alnum / max(chars, 1)) * min(words / 80, 1.0)


def should_use_ocr(text: str) -> bool:
    return text_quality_score(text) < 0.3


def extract_pdf_pages(file_path: str) -> tuple[list[str], int]:
    reader = PdfReader(file_path)
    page_texts = [normalize_whitespace(page.extract_text() or "") for page in reader.pages]
    return page_texts, len(page_texts)


def extract_docx_pages(file_path: str) -> list[str]:
    doc = DocxDocument(file_path)
    paragraphs = [paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()]
    return [normalize_whitespace("\n".join(paragraphs))]


def extract_text(file_path: str, mime_type: str) -> dict[str, Any]:
    native_pages: list[str] = []
    ocr_pages: list[str] = []
    extraction_method = "native"

    if mime_type == PDF_MIME:
        native_pages, page_count = extract_pdf_pages(file_path)
        low_quality_pages = [page for page in native_pages if should_use_ocr(page)]
        if low_quality_pages:
            ocr_pages, page_count = ocr_pdf(file_path)
            final_pages = ocr_pages
            extraction_method = "ocr" if all(should_use_ocr(page) for page in native_pages) else "hybrid"
        else:
            final_pages = native_pages
    elif mime_type.startswith(IMAGE_MIME_PREFIX):
        ocr_pages, page_count = ocr_image(file_path)
        final_pages = ocr_pages
        extraction_method = "ocr"
    elif mime_type == DOCX_MIME:
        final_pages = extract_docx_pages(file_path)
        page_count = 1
    elif mime_type == TEXT_MIME:
        final_pages = [Path(file_path).read_text(encoding="utf-8")]
        page_count = 1
    else:
        raise ValueError(f"Format non supporté: {mime_type}")

    final_pages = [normalize_whitespace(page) for page in final_pages if page and page.strip()]
    final_text = "\n\n".join(final_pages)
    return {
        "native_text": "\n\n".join(native_pages),
        "ocr_text": "\n\n".join(ocr_pages),
        "final_text": final_text,
        "page_texts": final_pages or [final_text],
        "used_ocr": bool(ocr_pages),
        "page_count": page_count,
        "extraction_method": extraction_method,
    }
