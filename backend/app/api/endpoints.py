from pathlib import Path
import asyncio
import hashlib
import secrets
import time
import uuid
import json
from collections import defaultdict, OrderedDict
from threading import Lock
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text, delete

from backend.app.core.config import settings
from backend.app.core.database import get_db
from backend.app.models.models import (
    SessionModel, MessageModel, EventModel, FeedbackModel,
    LeadModel, AssessmentResultModel, ChallengeResultModel,
    ShareCardModel, RedirectClickModel
)
from backend.app.schemas.chat import (
    SessionCreateRequest, SessionResponse, CopyReviewRequest,
    ChatRequest, ChatResponse,
    FeedbackRequest, FeedbackResponse,
    HealthStatus,
    LeadCreateRequest, LeadResponse,
    AssessmentSubmitRequest, AssessmentResultResponse,
    ChallengeSubmitRequest, ChallengeResultResponse,
    AchievementCheckRequest, AchievementCheckResponse,
    TeacherFlowRequest, TeacherFlowResponse,
    DataDeletionRequest, DataDeletionResponse,
    ShareCardRequest, ShareCardResponse,
    GamificationActivityRequest,
    ResumeCheckRequest, ResumeCheckResponse,
    PersonalGuideRequest, PersonalGuideResponse
)
from backend.app.llm.ollama import ollama_client
from backend.app.rag.claims import review_claims
from backend.app.rag.answer_engine import answer_engine, forget_session
from backend.app.rag.store import get_or_create_collection
from backend.app.marketing.playbook import playbook
from backend.app.marketing.composer import compose_response
from backend.app.marketing.assessment import score_placement_assessment
from backend.app.marketing.challenges import score_aptitude_challenge, evaluate_interview_answer
from backend.app.marketing.achievement_check import evaluate_achievements
from backend.app.marketing.teacher_flow import generate_teacher_pitch
from backend.app.marketing.lead_scoring import compute_lead_score_and_temperature, validate_lead_consent
from backend.app.marketing.cjn_leads import (
    CJNLeadsAPIError,
    DuplicateLeadError,
    acquire_submission_slot,
    build_cjn_leads_payload,
    forward_lead_to_cjn,
    normalize_lead_type,
    release_submission_slot,
    resolve_cjn_leads_target,
)
from backend.app.marketing.share_card import generate_share_card
from backend.app.marketing.gamification import get_daily_challenge, record_user_activity
from backend.app.marketing.resume_check import score_resume_quick_check
from backend.app.marketing.personal_guide import generate_personal_plan

router = APIRouter()

# Simple in-memory sliding window rate limiter
_request_timestamps = OrderedDict()
_limit_lock = Lock()
_active_sessions = OrderedDict()


def touch_session(sid: str):
    now = time.monotonic()
    _active_sessions[sid] = now
    _active_sessions.move_to_end(sid)
    while len(_active_sessions) > 2048 or next(iter(_active_sessions.values())) < now - 3600:
        old, _ = _active_sessions.popitem(last=False)
        forget_session(old)
        _session_declines.pop(old, None)


_session_declines = defaultdict(int)


def enforce_rate_limit(client_id: str):
    now = time.monotonic()
    cutoff = now - 60
    with _limit_lock:
        while _request_timestamps and next(iter(_request_timestamps.values()))[-1] <= cutoff:
            _request_timestamps.popitem(last=False)
        timestamps = [ts for ts in _request_timestamps.get(client_id, ()) if ts > cutoff]
        if len(timestamps) >= settings.RATE_LIMIT_PER_MINUTE:
            raise HTTPException(status_code=429, detail="Rate limit exceeded. Please wait a moment.")
        _request_timestamps[client_id] = timestamps + [now]
        _request_timestamps.move_to_end(client_id)


@router.get("/health", response_model=HealthStatus)
async def get_health(db: AsyncSession = Depends(get_db)):
    """System health endpoint reporting Database, Ollama, and Chroma status."""
    db_status = "unhealthy"
    try:
        if db is not None and await db.scalar(text("SELECT 1")) == 1:
            db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy ({type(e).__name__})"

    ollama_info = await ollama_client.check_health()

    chroma_info = {"status": "unhealthy", "document_count": 0}
    try:
        collection = await asyncio.to_thread(get_or_create_collection)
        count = await asyncio.to_thread(collection.count)
        chroma_info = {
            "status": "healthy" if count > 0 else "empty",
            "document_count": count,
            "collection_name": collection.name
        }
    except Exception as e:
        chroma_info["error"] = type(e).__name__

    overall = "healthy" if db_status == "healthy" and ollama_info.get("status") == "healthy" and chroma_info.get("status") == "healthy" else "degraded"

    return HealthStatus(
        status=overall,
        database=db_status,
        ollama=ollama_info,
        chroma=chroma_info
    )


@router.post("/session", response_model=SessionResponse)
async def create_session(req: SessionCreateRequest, db: AsyncSession = Depends(get_db)):
    """Create a new session with initial marketing variants and quick-reply buttons."""
    session_id = str(uuid.uuid4())
    token = secrets.token_urlsafe(32)
    variant = "A" if hash(session_id) % 2 == 0 else "B"
    opening_text = playbook.opening["variants"].get(variant, playbook.opening["variants"]["A"])
    buttons = playbook.opening["buttons"]

    if db is not None:
        session_obj = SessionModel(
            id=session_id,
            persona=req.persona,
            mode="DISCOVER",
            metadata_json={**req.metadata, "variant": variant, "erase_hash": hashlib.sha256(token.encode()).hexdigest()}
        )
        db.add(session_obj)
        await db.flush()
        event = EventModel(
            session_id=session_id,
            event_type="session_started",
            payload_json={"persona": req.persona, "variant": variant}
        )
        db.add(event)
        await db.commit()

    return SessionResponse(
        deletion_token=token,
        session_id=session_id,
        mode="DISCOVER",
        created_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        persona=req.persona,
        variant=variant,
        opening_message=opening_text,
        initial_buttons=buttons
    )


@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest, request: Request, db: AsyncSession = Depends(get_db)):
    """Process incoming chat query with rate limiting, RAG retrieval, guardrails, and Reply Contract."""
    client_ip = request.client.host if request.client else "unknown"
    enforce_rate_limit(client_ip)

    if len(req.message) > settings.MAX_INPUT_CHAR_LENGTH:
        raise HTTPException(
            status_code=400,
            detail=f"Message exceeds maximum length of {settings.MAX_INPUT_CHAR_LENGTH} characters."
        )

    session_id = req.session_id or str(uuid.uuid4())
    query_lower = req.message.lower().strip()

    if not query_lower:
        raise HTTPException(422, "Enter a question.")

    touch_session(session_id)
    # Track user declines
    decline_phrases = ["no", "no thanks", "not now", "stop", "later", "don't want", "no cta", "never"]
    if query_lower.rstrip(".!?") in decline_phrases:
        _session_declines[session_id] += 1

    current_declines = _session_declines[session_id]

    # Detect user path & interest (CJN-only)
    path = "candidate"
    interest = "general"
    if any(k in query_lower for k in ["college", "tpo", "faculty", "campus", "hod", "principal", "infomercial"]):
        path = "college"
        interest = "college"
    elif any(k in query_lower for k in ["employer", "company", "recruiter", "hiring", "hr ", "cabin"]):
        path = "employer"
        interest = "employer"
    elif any(k in query_lower for k in ["watch live", "live channel", "cjn tv", "shows"]):
        path = "exploring"
        interest = "watch_live"
    elif any(k in query_lower for k in ["job", "internship", "placement", "career", "interview", "resume", "aptitude"]):
        path = "candidate"
        interest = "placement"

    # Answer Engine v2: CJN-only hybrid RAG + golden answers + Ollama
    engine_result = await answer_engine.answer(req.message, session_id=session_id)

    # Compose response obeying the Reply Contract (Answer + Bridge + ONE CTA Button)
    custom_cta_id = engine_result.get("cta_id")
    if custom_cta_id == "employer_enquiry":
        path = "employer"
    elif custom_cta_id == "college_enquiry":
        path = "college"
    elif custom_cta_id == "candidate_signup":
        path = "candidate"
    composed = compose_response(
        answer=engine_result["answer"],
        path=path,
        interest=interest,
        session_id=session_id,
        declines_count=current_declines,
        offer_cross_sell=False
    )
    if engine_result.get("suppress_promo"):
        composed["cta"] = None
        composed["buttons"] = []
        composed["bridge"] = None
        composed["cross_sell"] = None
    else:
        if custom_cta_id and custom_cta_id in playbook.ctas:
            cta_info = playbook.get_cta_details(custom_cta_id)
            if cta_info:
                composed["cta"] = composed.get("cta") or {}
                dynamic_label = engine_result.get("cta_label") or cta_info["label"]
                composed["cta"]["id"] = custom_cta_id
                composed["cta"]["label"] = dynamic_label
                composed["cta"]["destination"] = cta_info["destination_url"]
                composed["cta"]["url"] = f"/r/{custom_cta_id}?variant=A&path={path}&session_id={session_id}"
                if cta_info.get("action_type"):
                    composed["cta"]["action_type"] = cta_info["action_type"]
                if cta_info.get("lead_type"):
                    composed["cta"]["lead_type"] = cta_info["lead_type"]
                if composed.get("buttons"):
                    composed["buttons"][0]["cta_id"] = custom_cta_id
                    composed["buttons"][0]["label"] = dynamic_label
                    composed["buttons"][0]["url"] = composed["cta"]["url"]
        if engine_result.get("workflow") in ("clarify", "resolved"):
            composed.update(cta=None, buttons=[])
    if not engine_result.get("suppress_promo") and engine_result.get("bridge") is not None and current_declines < 2:
        composed["bridge"] = engine_result["bridge"]

    token = None
    if db is not None:
        sess_check = await db.get(SessionModel, session_id)
        if not sess_check:
            token = secrets.token_urlsafe(32)
            db.add(SessionModel(
                id=session_id,
                persona="student",
                mode="DISCOVER",
                metadata_json={"source": "direct_chat", "erase_hash": hashlib.sha256(token.encode()).hexdigest()}
            ))
            await db.flush()

        user_msg = MessageModel(
            session_id=session_id,
            role="user",
            content=req.message,
            metadata_json={}
        )
        asst_msg = MessageModel(
            session_id=session_id,
            role="assistant",
            content=composed["answer"],
            metadata_json={
                "sources": engine_result.get("sources", []),
                "confidence": engine_result.get("confidence", 0.0),
                "support_score": engine_result.get("support_score", 1.0),
                "answer_id": engine_result.get("card_id"),
                "guardrail_triggered": engine_result.get("guardrail_triggered"),
                "tier": engine_result.get("tier"),
                "bridge": composed["bridge"],
                "cta": composed["cta"]
            }
        )
        event = EventModel(
            session_id=session_id,
            event_type="query_answered",
            payload_json={
                "confidence": engine_result.get("confidence", 0.0),
                "support_score": engine_result.get("support_score", 1.0),
                "answer_id": engine_result.get("card_id"),
                "path": path,
                "tier": engine_result.get("tier"),
                "workflow": engine_result.get("workflow"),
                "cta_id": (composed.get("cta") or {}).get("id"),
            }
        )
        db.add(user_msg)
        db.add(asst_msg)
        db.add(event)
        await db.commit()

    return ChatResponse(
        evidence=engine_result.get("evidence", []),
        deletion_token=token,
        session_id=session_id,
        answer=composed["answer"],
        support_score=engine_result.get("support_score", 0.0),
        sources=engine_result.get("sources", []),
        confidence=engine_result.get("confidence", 0.0),
        guardrail_triggered=engine_result.get("guardrail_triggered"),
        bridge=composed["bridge"],
        cta=composed["cta"],
        buttons=composed["buttons"],
        cross_sell=composed["cross_sell"],
        tier=engine_result.get("tier"),
        answer_id=engine_result.get("card_id"),
        follow_up_chips=engine_result.get("follow_up_chips", [])
    )


@router.post("/chat/stream")
async def chat_stream_endpoint(req: ChatRequest, request: Request, db: AsyncSession = Depends(get_db)):
    """Emit only a fully grounded, committed reply, including its real metadata."""
    reply = await chat_endpoint(req, request, db)

    async def event_generator():
        meta_payload = reply.model_dump(exclude={"answer"})
        meta_payload.update(type="meta", card_id=reply.answer_id)
        yield f"data: {json.dumps(meta_payload)}\n\n"
        full_ans = reply.answer
        words = full_ans.split(" ")
        for i, word in enumerate(words):
            chunk = word if i == 0 else " " + word
            yield f"data: {json.dumps({'type': 'token', 'token': chunk})}\n\n"

        # 3. Done event
        yield f"data: {json.dumps({'type': 'done', 'full_answer': full_ans})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
    )


@router.post("/assessment/submit", response_model=AssessmentResultResponse)
async def submit_assessment(req: AssessmentSubmitRequest, db: AsyncSession = Depends(get_db)):
    """Evaluate 9-question placement readiness assessment using pure Python code scoring."""
    scoring = score_placement_assessment(req.answers)
    weakest = scoring["weakest_area"]

    composed = compose_response(
        answer=scoring["coaching_summary"],
        path="job",
        interest=weakest,
        session_id=req.session_id,
        offer_cross_sell=True
    )

    assessment_id = str(uuid.uuid4())

    if db is not None:
        record = AssessmentResultModel(
            id=assessment_id,
            session_id=req.session_id,
            path="job",
            score=scoring["score"],
            weakest_area=weakest,
            strengths_json=scoring["strengths"],
            improvements_json=scoring["improvements"],
            answers_json=req.answers
        )
        event = EventModel(
            session_id=req.session_id,
            event_type="assessment_completed",
            payload_json={"score": scoring["score"], "weakest_area": weakest}
        )
        db.add(record)
        db.add(event)
        await db.commit()

    return AssessmentResultResponse(
        assessment_id=assessment_id,
        score=scoring["score"],
        weakest_area=weakest,
        strengths=scoring["strengths"],
        improvements=scoring["improvements"],
        coaching_summary=scoring["coaching_summary"],
        bridge=composed["bridge"] or "Take the next step in your career journey:",
        cta=composed["cta"] or {"label": "Prepare with AI on CJN", "url": "/r/job_interview"},
        cross_sell=composed["cross_sell"]
    )


@router.post("/challenge/submit", response_model=ChallengeResultResponse)
async def submit_challenge(req: ChallengeSubmitRequest, db: AsyncSession = Depends(get_db)):
    """Submit aptitude quiz or mock interview challenge with deterministic or rubric evaluation."""
    challenge_id = str(uuid.uuid4())
    is_correct = None

    if req.challenge_type == "aptitude":
        res = score_aptitude_challenge(req.question_id, req.answer)
        is_correct = res["is_correct"]
        score = res["score"]
        feedback = res["feedback"]
        tip = res["tip"]
        composed = compose_response(
            answer=feedback,
            path="job",
            interest="skills",
            session_id=req.session_id
        )
    elif req.challenge_type == "interview":
        res = await evaluate_interview_answer(req.answer)
        score = res["score"]
        feedback = res["feedback"]
        tip = res["tip"]
        composed = compose_response(
            answer=feedback,
            path="job",
            interest="interview",
            session_id=req.session_id
        )
    else:
        raise HTTPException(status_code=400, detail="Invalid challenge_type. Must be 'aptitude' or 'interview'.")

    if db is not None:
        rec = ChallengeResultModel(
            id=challenge_id,
            session_id=req.session_id,
            challenge_type=req.challenge_type,
            question_id=req.question_id,
            user_answer=req.answer,
            is_correct=is_correct,
            score=score,
            feedback=feedback
        )
        event = EventModel(
            session_id=req.session_id,
            event_type="challenge_completed",
            payload_json={"challenge_type": req.challenge_type, "score": score}
        )
        db.add(rec)
        db.add(event)
        await db.commit()

    return ChallengeResultResponse(
        challenge_id=challenge_id,
        is_correct=is_correct,
        score=score,
        feedback=feedback,
        tip=tip,
        bridge=composed["bridge"] or "Keep refining your professional skills:",
        cta=composed["cta"] or {"label": "Practice Live on CJN", "url": "/r/job_interview"}
    )


@router.post("/achievement-check", response_model=AchievementCheckResponse)
async def check_achievements(req: AchievementCheckRequest, db: AsyncSession = Depends(get_db)):
    """Estimate CJN readiness milestones (assistant simulation)."""
    result = evaluate_achievements(req.achievements)
    composed = compose_response(
        answer=result["profile_summary"],
        path="candidate",
        interest="placement",
        session_id=req.session_id
    )

    if db is not None:
        event = EventModel(
            session_id=req.session_id,
            event_type="achievement_check_completed",
            payload_json={"points": result["total_estimated_points"]}
        )
        db.add(event)
        await db.commit()

    return AchievementCheckResponse(
        total_estimated_points=result["total_estimated_points"],
        point_type=result["point_type"],
        soft_rewards=result["soft_rewards"],
        achievements_breakdown=result["achievements_breakdown"],
        profile_summary=result["profile_summary"],
        disclaimer=result["disclaimer"],
        bridge=composed["bridge"] or "Explore CJN candidate features:",
        cta=composed["cta"] or {"label": "Join as a candidate", "url": "/r/candidate_signup"}
    )


@router.post("/teacher-flow", response_model=TeacherFlowResponse)
async def teacher_flow_endpoint(req: TeacherFlowRequest, db: AsyncSession = Depends(get_db)):
    """College & TPO 3-question diagnostic returning a CJN college plan."""
    pitch = generate_teacher_pitch(req.answers)
    composed = compose_response(
        answer=pitch.get("summary", pitch.get("executive_summary", "")),
        path="college",
        interest="college",
        session_id=req.session_id
    )

    if db is not None:
        event = EventModel(
            session_id=req.session_id,
            event_type="teacher_flow_completed",
            payload_json={"role": pitch["role_addressed"]}
        )
        db.add(event)
        await db.commit()

    return TeacherFlowResponse(
        executive_summary=pitch["executive_summary"],
        role_addressed=pitch["role_addressed"],
        key_pillars=pitch["key_pillars"],
        call_to_action=pitch["call_to_action"],
        cta_id=pitch["cta_id"],
        disclaimer=pitch["disclaimer"],
        bridge=composed["bridge"] or "Connect with our campus partnership team:",
        cta=composed["cta"] or {"label": "Schedule Institutional Demo", "url": "/r/teacher_lead"}
    )


@router.post("/lead", response_model=LeadResponse)
async def submit_lead(req: LeadCreateRequest, db: AsyncSession = Depends(get_db)):
    """
    Consented DPDP lead capture endpoint.
    Validates DEV/TEST environment allowlist, prevents duplicate submissions,
    forwards to CJN's official POST /api/leads endpoint (without utm, hp, or elapsedMs),
    and persists locally in PostgreSQL only after HTTP 200 {"ok": true}.
    """
    validate_lead_consent(req.consent, consent_version=settings.CONSENT_VERSION)

    try:
        resolve_cjn_leads_target()
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    org_val = req.organization or req.college
    msg_val = req.message or req.notes
    lead_type = normalize_lead_type(req.leadType)

    try:
        dedup_key = acquire_submission_slot(req.email, lead_type, org_val)
    except DuplicateLeadError as exc:
        raise HTTPException(status_code=409, detail=str(exc))

    lead_id = str(uuid.uuid4())
    accepted = False
    try:
        payload = build_cjn_leads_payload(
            name=req.name,
            email=req.email,
            lead_type=lead_type,
            organization=org_val,
            role=req.role,
            phone=req.phone,
            message=msg_val,
            landing_page=req.landingPage,
        )
        env_name, _ = await forward_lead_to_cjn(payload, lead_id=lead_id)
        accepted = True
    except CJNLeadsAPIError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        release_submission_slot(dedup_key, accepted=accepted)

    score_input = {
        **req.model_dump(),
        "college": org_val,
        "notes": msg_val,
        "is_institution": req.is_institution or lead_type in ("college", "employer", "sponsor"),
    }
    lead_score, temperature = compute_lead_score_and_temperature(score_input)

    if db is not None:
        lead_obj = LeadModel(
            id=lead_id,
            session_id=req.session_id,
            name=req.name.strip(),
            email=req.email.strip(),
            phone=req.phone.strip() if req.phone else None,
            role=req.role.strip() if req.role else None,
            college=org_val.strip() if org_val else None,
            notes=msg_val.strip() if msg_val else None,
            consent=req.consent,
            consent_version=settings.CONSENT_VERSION,
            lead_score=lead_score,
            temperature=temperature,
            is_institution=req.is_institution or lead_type in ("college", "employer", "sponsor"),
            utm_campaign=lead_type,
            utm_content="chatbot",
        )
        event = EventModel(
            session_id=req.session_id,
            event_type="lead_submitted",
            payload_json={
                "lead_id": lead_id,
                "lead_type": lead_type,
                "env": env_name,
                "temperature": temperature,
                "lead_score": lead_score,
            },
        )
        db.add(lead_obj)
        db.add(event)
        await db.commit()

    return LeadResponse(
        lead_id=lead_id,
        status="accepted",
        official_ok=True,
        environment=env_name,
        lead_type=lead_type,
        source="chatbot",
        lead_score=lead_score,
        temperature=temperature,
        consent_recorded=True,
    )


@router.delete("/data", response_model=DataDeletionResponse)
async def delete_user_data(req: DataDeletionRequest, db: AsyncSession = Depends(get_db)):
    """Session-scoped erasure. An email address is never proof of ownership."""
    sid = req.session_id
    if not sid or req.email:
        raise HTTPException(400, "Provide only the active session ID.")
    if db is None:
        raise HTTPException(503, "Storage unavailable")

    session = await db.get(SessionModel, sid)
    expected = session.metadata_json.get("erase_hash") if session else None
    if not expected or not secrets.compare_digest(expected, hashlib.sha256(req.deletion_token.encode()).hexdigest()):
        raise HTTPException(403, "Invalid deletion credentials.")
    cards = await db.scalars(select(ShareCardModel.id).where(ShareCardModel.session_id == sid))
    card_ids = list(cards)
    deleted = {}
    # Leads use SET NULL, and clicks/cards have no cascading foreign key.
    for table in (LeadModel, RedirectClickModel, ShareCardModel, SessionModel):
        column = table.id if table is SessionModel else table.session_id
        result = await db.execute(delete(table).where(column == sid))
        deleted[table.__tablename__] = result.rowcount
    for card_id in card_ids:
        if not card_id.replace("-", "").isalnum():
            raise HTTPException(500, "Invalid stored card identifier")
        (Path("static/cards") / f"card_{card_id}.png").unlink(missing_ok=True)
    await db.commit()
    _active_sessions.pop(sid, None)
    forget_session(sid)
    _session_declines.pop(sid, None)

    return DataDeletionResponse(
        status="success",
        deleted_records=deleted,
        message="Session deletion completed."
    )


@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(req: FeedbackRequest, db: AsyncSession = Depends(get_db)):
    """Submit thumbs up (+1) or thumbs down (-1) feedback with optional answer_id."""
    feedback_id = str(uuid.uuid4())
    if db is not None:
        comment_val = req.comment or (f"answer_id={req.answer_id}" if req.answer_id else None)
        feedback = FeedbackModel(
            id=feedback_id,
            session_id=req.session_id,
            message_id=req.message_id,
            rating=req.rating,
            comment=comment_val
        )
        db.add(feedback)
        if req.answer_id:
            db.add(EventModel(
                session_id=req.session_id,
                event_type="feedback_submitted",
                payload_json={
                    "feedback_id": feedback_id,
                    "answer_id": req.answer_id,
                    "message_id": req.message_id,
                    "rating": req.rating,
                }
            ))
        await db.commit()

    return FeedbackResponse(
        status="recorded",
        feedback_id=feedback_id
    )


@router.post("/card/generate", response_model=ShareCardResponse)
async def create_share_card(req: ShareCardRequest, db: AsyncSession = Depends(get_db)):
    """Generate high-resolution 1200x630 branded share card with Pillow."""
    if db is None or not await db.get(SessionModel, req.session_id):
        raise HTTPException(404, "Start a chat before creating a card.")
    card_info = await asyncio.to_thread(generate_share_card,
        nickname=req.nickname,
        score=req.score,
        badge=req.badge
    )

    if db is not None:
        card_obj = ShareCardModel(
            id=card_info["card_id"],
            session_id=req.session_id,
            nickname=card_info["nickname"],
            score=card_info["score"],
            badge=card_info["badge"],
            invite_code=card_info["invite_code"],
            card_path=card_info["card_path"]
        )
        event = EventModel(
            session_id=req.session_id,
            event_type="share_card_generated",
            payload_json={"card_id": card_info["card_id"], "invite_code": card_info["invite_code"]}
        )
        db.add(card_obj)
        db.add(event)
        try:
            await db.commit()
        except Exception:
            Path(card_info["card_path"]).unlink(missing_ok=True)
            raise

    return ShareCardResponse(
        card_id=card_info["card_id"],
        nickname=card_info["nickname"],
        score=card_info["score"],
        badge=card_info["badge"],
        card_url=card_info["card_url"],
        invite_code=card_info["invite_code"],
        invite_url=card_info["invite_url"]
    )


@router.get("/gamification/daily")
async def get_daily_gamification(date: str | None = None):
    """Fetch daily challenge drill question and retention prompt."""
    return get_daily_challenge(date)


@router.post("/gamification/activity")
async def log_gamification_activity(req: GamificationActivityRequest, db: AsyncSession = Depends(get_db)):
    """Record daily user drill activity and calculate streaks and milestone badges."""
    return await record_user_activity(
        session_id=req.session_id,
        user_date=req.user_date,
        activity_type=req.activity_type,
        db=db
    )


@router.post("/resume/check", response_model=ResumeCheckResponse)
async def check_resume_endpoint(req: ResumeCheckRequest):
    """
    Module M-B: Resume Quick Check endpoint.
    Evaluates up to 4000 characters against code rubric. Zero text storage.
    """
    res = score_resume_quick_check(req.resume_text)
    return ResumeCheckResponse(**res)


@router.post("/personal-guide", response_model=PersonalGuideResponse)
async def personal_guide_endpoint(req: PersonalGuideRequest):
    """Personal Guide: generates a 3-step action plan and 2 personalized CTAs."""
    plan = generate_personal_plan({"role": req.role, "year": req.year, "goal": req.goal})
    return PersonalGuideResponse(**plan)



@router.post("/copy-review")
def review_copy(req: CopyReviewRequest, request: Request):
    """Review up to eight lines locally without saving campaign drafts."""
    enforce_rate_limit(request.client.host if request.client else "unknown")
    lines = [line.strip() for line in req.text.splitlines() if line.strip()]
    if not 1 <= len(lines) <= 8 or any(len(line) > 300 for line in lines):
        raise HTTPException(422, "Use 1–8 claims, each up to 300 characters.")
    return {"reviews": review_claims(lines)}
