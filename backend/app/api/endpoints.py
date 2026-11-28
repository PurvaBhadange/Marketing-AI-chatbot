import time
from collections import defaultdict
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text

from backend.app.core.config import settings
from backend.app.core.database import get_db, AsyncSessionLocal
from backend.app.models.models import SessionModel, MessageModel, EventModel, FeedbackModel
from backend.app.schemas.chat import (
    SessionCreateRequest, SessionResponse,
    ChatRequest, ChatResponse,
    FeedbackRequest, FeedbackResponse,
    HealthStatus
)
from backend.app.llm.ollama import ollama_client
from backend.app.rag.retriever import rag_retriever
from backend.app.rag.store import get_or_create_collection

router = APIRouter()

# Simple in-memory sliding window rate limiter
_request_timestamps = defaultdict(list)

def enforce_rate_limit(client_id: str):
    now = time.time()
    cutoff = now - 60.0
    # Clean old timestamps
    timestamps = [ts for ts in _request_timestamps[client_id] if ts > cutoff]
    if len(timestamps) >= settings.RATE_LIMIT_PER_MINUTE:
        raise HTTPException(status_code=429, detail="Rate limit exceeded. Please wait a moment.")
    timestamps.append(now)
    _request_timestamps[client_id] = timestamps

@router.get("/health", response_model=HealthStatus)
async def get_health():
    """System health endpoint reporting Database, Ollama, and Chroma status."""
    # 1. Database check
    db_status = "unhealthy"
    try:
        async with AsyncSessionLocal() as session:
            res = await session.execute(text("SELECT 1;"))
            if res.scalar() == 1:
                db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy ({type(e).__name__})"

    # 2. Ollama check
    ollama_info = await ollama_client.check_health()

    # 3. Chroma check
    chroma_info = {"status": "unhealthy", "document_count": 0}
    try:
        collection = get_or_create_collection()
        count = collection.count()
        chroma_info = {
            "status": "healthy" if count > 0 else "empty",
            "document_count": count,
            "collection_name": collection.name
        }
    except Exception as e:
        chroma_info["error"] = str(e)

    overall = "healthy" if db_status == "healthy" and ollama_info.get("status") == "healthy" and chroma_info.get("status") == "healthy" else "degraded"

    return HealthStatus(
        status=overall,
        database=db_status,
        ollama=ollama_info,
        chroma=chroma_info
    )

@router.post("/session", response_model=SessionResponse)
async def create_session(req: SessionCreateRequest, db: AsyncSession = Depends(get_db)):
    """Create a new anonymous session."""
    session_obj = SessionModel(
        persona=req.persona,
        mode="DISCOVER",
        metadata_json=req.metadata
    )
    db.add(session_obj)
    await db.commit()
    await db.refresh(session_obj)

    # Log session start event
    event = EventModel(
        session_id=session_obj.id,
        event_type="session_started",
        payload_json={"persona": req.persona}
    )
    db.add(event)
    await db.commit()

    return SessionResponse(
        session_id=session_obj.id,
        mode=session_obj.mode,
        created_at=session_obj.created_at.isoformat(),
        persona=session_obj.persona
    )

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest, request: Request, db: AsyncSession = Depends(get_db)):
    """Process incoming chat query with rate limiting, RAG retrieval, and guardrails."""
    client_ip = request.client.host if request.client else "unknown"
    enforce_rate_limit(client_ip)

    # Length limit check
    if len(req.message) > settings.MAX_INPUT_CHAR_LENGTH:
        raise HTTPException(
            status_code=400,
            detail=f"Message exceeds maximum length of {settings.MAX_INPUT_CHAR_LENGTH} characters."
        )

    # Verify or create session
    session_id = req.session_id
    if session_id:
        result = await db.execute(select(SessionModel).where(SessionModel.id == session_id))
        session_obj = result.scalar_one_or_none()
        if not session_obj:
            session_id = None

    if not session_id:
        session_obj = SessionModel(mode="DISCOVER", persona="student")
        db.add(session_obj)
        await db.commit()
        await db.refresh(session_obj)
        session_id = session_obj.id

    # Record user message
    user_msg = MessageModel(
        session_id=session_id,
        role="user",
        content=req.message,
        metadata_json={}
    )
    db.add(user_msg)
    await db.commit()

    # RAG Retrieval & Generation
    rag_result = await rag_retriever.answer_question(req.message)

    # Record assistant message
    asst_msg = MessageModel(
        session_id=session_id,
        role="assistant",
        content=rag_result["answer"],
        metadata_json={
            "sources": rag_result["sources"],
            "confidence": rag_result["confidence"],
            "guardrail_triggered": rag_result.get("guardrail_triggered")
        }
    )
    db.add(asst_msg)

    # Log query event
    event = EventModel(
        session_id=session_id,
        event_type="query_answered",
        payload_json={"confidence": rag_result["confidence"]}
    )
    db.add(event)
    await db.commit()

    return ChatResponse(
        session_id=session_id,
        answer=rag_result["answer"],
        sources=rag_result["sources"],
        confidence=rag_result["confidence"],
        guardrail_triggered=rag_result.get("guardrail_triggered")
    )

@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(req: FeedbackRequest, db: AsyncSession = Depends(get_db)):
    """Submit thumbs up (+1) or thumbs down (-1) feedback."""
    feedback = FeedbackModel(
        session_id=req.session_id,
        message_id=req.message_id,
        rating=req.rating,
        comment=req.comment
    )
    db.add(feedback)
    await db.commit()
    await db.refresh(feedback)

    return FeedbackResponse(
        status="recorded",
        feedback_id=feedback.id
    )
