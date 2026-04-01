import mimetypes
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.deps.auth import get_current_user
from app.models.document import Document
from app.models.user import User
from app.schemas.document import DocumentResponse, UrlImportRequest
from app.services.tasks import process_document, save_upload_file
from app.services.vector_store import delete_document_chunks

router = APIRouter(prefix="/documents", tags=["documents"])
upload_dir = Path(settings.upload_dir)
upload_dir.mkdir(parents=True, exist_ok=True)


@router.get("", response_model=list[DocumentResponse])
def list_documents(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(Document)
        .filter(Document.owner_id == current_user.id)
        .order_by(Document.created_at.desc())
        .all()
    )


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    document = (
        db.query(Document)
        .filter(Document.id == document_id, Document.owner_id == current_user.id)
        .first()
    )
    if not document:
        raise HTTPException(status_code=404, detail="Document introuvable")
    return document


@router.post("/upload", response_model=DocumentResponse, status_code=202)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    filename = file.filename or "document"
    safe_name = f"{uuid.uuid4().hex}-{Path(filename).name}"
    destination = upload_dir / safe_name
    save_upload_file(file.file, destination)

    mime_type = file.content_type or mimetypes.guess_type(filename)[0] or "application/octet-stream"
    document = Document(
        owner_id=current_user.id,
        title=filename,
        source_type="upload",
        source_value=str(destination),
        mime_type=mime_type,
        status="queued",
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    task = process_document.delay(document.id)
    document.task_id = task.id
    db.commit()
    db.refresh(document)
    return document


@router.post("/from-url", response_model=DocumentResponse, status_code=202)
def create_document_from_url(
    payload: UrlImportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    document = Document(
        owner_id=current_user.id,
        title=payload.title or str(payload.url),
        source_type="url",
        source_value=str(payload.url),
        mime_type="text/html",
        status="queued",
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    task = process_document.delay(document.id)
    document.task_id = task.id
    db.commit()
    db.refresh(document)
    return document


@router.delete("/{document_id}")
def delete_document(document_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    document = (
        db.query(Document)
        .filter(Document.id == document_id, Document.owner_id == current_user.id)
        .first()
    )
    if not document:
        raise HTTPException(status_code=404, detail="Document introuvable")
    delete_document_chunks(document.id)
    db.delete(document)
    db.commit()
    return {"success": True}
