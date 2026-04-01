from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps.auth import get_current_user
from app.models.document import Document
from app.models.user import User
from app.schemas.summary import SummaryRequest, SummaryResponse
from app.services.rag import summarize_text

router = APIRouter(prefix="/documents", tags=["summaries"])


@router.post("/{document_id}/summarize", response_model=SummaryResponse)
def summarize_document(
    document_id: int,
    payload: SummaryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    document = (
        db.query(Document)
        .filter(Document.id == document_id, Document.owner_id == current_user.id)
        .first()
    )
    if not document:
        raise HTTPException(status_code=404, detail="Document introuvable")
    if not document.raw_text:
        raise HTTPException(status_code=400, detail="Aucun texte disponible pour ce document")
    return SummaryResponse(summary=summarize_text(document.raw_text, payload.mode))
