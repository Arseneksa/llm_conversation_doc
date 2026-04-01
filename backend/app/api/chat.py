from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps.auth import get_current_user
from app.models.conversation import Conversation
from app.models.document import Document
from app.models.message import Message
from app.models.user import User
from app.schemas.chat import ChatRequest, ChatResponse, SourceChunk
from app.services.rag import answer_question

router = APIRouter(prefix="/documents", tags=["chat"])


@router.post("/{document_id}/chat", response_model=ChatResponse)
def chat_with_document(
    document_id: int,
    payload: ChatRequest,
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
    if document.status != "ready":
        raise HTTPException(status_code=400, detail="Document non prêt")

    if payload.conversation_id:
        conversation = (
            db.query(Conversation)
            .filter(Conversation.id == payload.conversation_id, Conversation.document_id == document_id)
            .first()
        )
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation introuvable")
    else:
        conversation = Conversation(document_id=document_id)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    db.add(Message(conversation_id=conversation.id, role="user", content=payload.question))
    answer, results = answer_question(document_id, payload.question)
    db.add(Message(conversation_id=conversation.id, role="assistant", content=answer))
    db.commit()

    sources = [
        SourceChunk(
            citation=result.payload.get("citation", "source inconnue"),
            page=result.payload.get("page"),
            chunk_index=result.payload.get("chunk_index", 0),
            score=float(result.score),
            text=result.payload.get("text", ""),
        )
        for result in results
    ]
    return ChatResponse(conversation_id=conversation.id, answer=answer, sources=sources)
