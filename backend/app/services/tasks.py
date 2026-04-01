import mimetypes
import shutil
from pathlib import Path

from celery import Celery

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.document import Document
from app.services.chunker import chunk_pages
from app.services.embeddings import get_embedding
from app.services.file_parser import extract_text
from app.services.url_loader import load_url_text
from app.services.vector_store import delete_document_chunks, index_chunk_records

celery_app = Celery("docchat", broker=settings.redis_url, backend=settings.redis_url)


@celery_app.task(name="process_document")
def process_document(document_id: int):
    db = SessionLocal()
    try:
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            return {"error": "document_not_found"}

        document.status = "processing"
        db.commit()

        if document.source_type == "upload":
            mime_type = document.mime_type or mimetypes.guess_type(document.source_value or "")[0] or "application/octet-stream"
            extracted = extract_text(document.source_value or "", mime_type)
            text = extracted["final_text"]
            page_texts = extracted["page_texts"]
            document.ocr_used = extracted["used_ocr"]
            document.extraction_method = extracted["extraction_method"]
            document.page_count = extracted["page_count"]
        else:
            text = load_url_text(document.source_value or "")
            page_texts = [text]
            document.ocr_used = False
            document.extraction_method = "native"
            document.page_count = 1

        chunk_records = chunk_pages(page_texts)
        embeddings = [get_embedding(record["text"]) for record in chunk_records] if chunk_records else []
        delete_document_chunks(document_id)
        if embeddings:
            index_chunk_records(document_id, chunk_records, embeddings)

        document.raw_text = text
        document.status = "ready"
        document.error_message = None
        db.commit()
        return {"status": "ready", "document_id": document_id, "chunks": len(chunk_records)}
    except Exception as exc:
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            document.status = "error"
            document.error_message = str(exc)
            db.commit()
        raise
    finally:
        db.close()


def save_upload_file(source_file, destination: Path):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with open(destination, "wb") as buffer:
        shutil.copyfileobj(source_file, buffer)
