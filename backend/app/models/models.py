import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, Text, Integer, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from backend.app.core.database import Base

def generate_uuid() -> str:
    return str(uuid.uuid4())

def get_utc_now() -> datetime:
    return datetime.now(timezone.utc)

class SessionModel(Base):
    __tablename__ = "sessions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=get_utc_now, onupdate=get_utc_now, nullable=False)
    persona = Column(String(50), nullable=True)  # student, teacher, fresher, employer
    mode = Column(String(50), default="DISCOVER", nullable=False)  # DISCOVER, PLAY, EXPLORE
    metadata_json = Column(JSONB, default=dict, nullable=False)
    is_test = Column(Boolean, default=False, nullable=False)

    messages = relationship("MessageModel", back_populates="session", cascade="all, delete-orphan")
    events = relationship("EventModel", back_populates="session", cascade="all, delete-orphan")
    feedback = relationship("FeedbackModel", back_populates="session", cascade="all, delete-orphan")
    assessments = relationship("AssessmentResultModel", back_populates="session", cascade="all, delete-orphan")
    challenges = relationship("ChallengeResultModel", back_populates="session", cascade="all, delete-orphan")
    gamification = relationship("GamificationModel", back_populates="session", uselist=False, cascade="all, delete-orphan")


class MessageModel(Base):
    __tablename__ = "messages"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)
    metadata_json = Column(JSONB, default=dict, nullable=False)

    session = relationship("SessionModel", back_populates="messages")


class EventModel(Base):
    __tablename__ = "events"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=True, index=True)
    event_type = Column(String(100), nullable=False, index=True)
    payload_json = Column(JSONB, default=dict, nullable=False)
    is_demo = Column(Boolean, default=False, nullable=False)
    is_test = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)

    session = relationship("SessionModel", back_populates="events")


class FeedbackModel(Base):
    __tablename__ = "feedback"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    message_id = Column(String(36), nullable=True, index=True)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=True, index=True)
    rating = Column(Integer, nullable=False)  # +1 (thumbs up), -1 (thumbs down)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)

    session = relationship("SessionModel", back_populates="feedback")


class LeadModel(Base):
    __tablename__ = "leads"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="SET NULL"), nullable=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=True)
    role = Column(String(50), nullable=True)
    college = Column(String(255), nullable=True)
    notes = Column(Text, nullable=True)
    consent = Column(Boolean, default=True, nullable=False)
    consent_version = Column(String(50), nullable=False)
    lead_score = Column(Integer, default=0, nullable=False)
    temperature = Column(String(20), default="cold", nullable=False)  # hot, warm, cold
    lead_type = Column(String(50), default="standard", nullable=False)  # standard, question (Ask the Team)
    is_institution = Column(Boolean, default=False, nullable=False)
    utm_source = Column(String(100), default="chatbot", nullable=False)
    utm_medium = Column(String(100), default="widget", nullable=False)
    utm_campaign = Column(String(100), nullable=True)
    utm_content = Column(String(100), nullable=True)
    is_demo = Column(Boolean, default=False, nullable=False)
    is_test = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)


class AssessmentResultModel(Base):
    __tablename__ = "assessments"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    path = Column(String(50), default="job", nullable=False)
    score = Column(Integer, nullable=False)  # 0 to 100
    weakest_area = Column(String(50), nullable=True)
    strengths_json = Column(JSONB, default=list, nullable=False)
    improvements_json = Column(JSONB, default=list, nullable=False)
    answers_json = Column(JSONB, default=dict, nullable=False)
    is_demo = Column(Boolean, default=False, nullable=False)
    is_test = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)

    session = relationship("SessionModel", back_populates="assessments")


class ChallengeResultModel(Base):
    __tablename__ = "challenge_results"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    challenge_type = Column(String(50), nullable=False)  # aptitude, interview
    question_id = Column(String(50), nullable=True)
    user_answer = Column(Text, nullable=True)
    is_correct = Column(Boolean, nullable=True)
    score = Column(Integer, default=0, nullable=False)
    feedback = Column(Text, nullable=True)
    is_demo = Column(Boolean, default=False, nullable=False)
    is_test = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)

    session = relationship("SessionModel", back_populates="challenges")


class GamificationModel(Base):
    __tablename__ = "gamification"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    points = Column(Integer, default=0, nullable=False)
    streak_days = Column(Integer, default=1, nullable=False)
    last_active_date = Column(String(10), nullable=True)  # YYYY-MM-DD
    badges_json = Column(JSONB, default=list, nullable=False)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=get_utc_now, onupdate=get_utc_now, nullable=False)

    session = relationship("SessionModel", back_populates="gamification")


class RedirectClickModel(Base):
    __tablename__ = "redirect_clicks"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    cta_id = Column(String(100), nullable=False, index=True)
    session_id = Column(String(36), nullable=True, index=True)
    destination_url = Column(String(500), nullable=False)
    variant = Column(String(10), default="A", nullable=False)
    path = Column(String(50), nullable=True)
    product = Column(String(50), nullable=True)
    stage = Column(String(50), nullable=True)
    utm_source = Column(String(100), default="chatbot", nullable=False)
    utm_medium = Column(String(100), default="widget", nullable=False)
    utm_campaign = Column(String(100), nullable=True)
    utm_content = Column(String(100), nullable=True)
    is_demo = Column(Boolean, default=False, nullable=False)
    is_test = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)


class ShareCardModel(Base):
    __tablename__ = "share_cards"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    session_id = Column(String(36), nullable=True, index=True)
    nickname = Column(String(100), nullable=False)
    score = Column(Integer, nullable=True)
    badge = Column(String(100), nullable=True)
    invite_code = Column(String(50), nullable=False, unique=True)
    card_path = Column(String(255), nullable=True)
    is_demo = Column(Boolean, default=False, nullable=False)
    is_test = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)
