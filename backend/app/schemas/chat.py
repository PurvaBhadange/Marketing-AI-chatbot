from pydantic import BaseModel, Field, EmailStr
from typing import Any

class SessionCreateRequest(BaseModel):
    persona: str | None = Field(default="student", description="User persona")
    metadata: dict[str, Any] = Field(default_factory=dict)

class SessionResponse(BaseModel):
    deletion_token: str
    session_id: str
    mode: str
    created_at: str
    persona: str | None
    variant: str = "A"
    opening_message: str | None = None
    initial_buttons: list[dict[str, Any]] = Field(default_factory=list)

class ChatRequest(BaseModel):
    session_id: str | None = Field(default=None, min_length=1, max_length=36, pattern=r"^[a-zA-Z0-9_-]+$", description="Active session UUID")
    message: str = Field(..., min_length=1, max_length=1000, description="User prompt message")
    is_test: bool = Field(default=False, description="Whether request is an automated test/benchmark")

class ChatResponse(BaseModel):
    evidence: list[str] = Field(default_factory=list)
    deletion_token: str | None = None
    session_id: str
    answer: str
    sources: list[str] = Field(default_factory=list)
    support_score: float = 0.0
    confidence: float = 0.0
    guardrail_triggered: str | None = None
    bridge: str | None = None
    cta: dict[str, Any] | None = None
    buttons: list[dict[str, Any]] = Field(default_factory=list)
    cross_sell: dict[str, Any] | None = None
    tier: str | None = Field(default=None, description="Answer Engine Tier used: tier_1_flagship, tier_1_golden, tier_2_rag_llm, tier_4_unknown")
    answer_id: str | None = Field(default=None, description="Flagship or retrieved source identifier for this answer")
    follow_up_chips: list[str] = Field(default_factory=list, description="Contextual follow-up suggestions from card")

class FeedbackRequest(BaseModel):
    session_id: str
    message_id: str | None = None
    answer_id: str | None = None
    rating: int = Field(..., ge=-1, le=1, description="+1 for thumbs up, -1 for thumbs down")
    comment: str | None = None

class FeedbackResponse(BaseModel):
    status: str
    feedback_id: str

class HealthStatus(BaseModel):
    status: str
    database: str
    ollama: dict[str, Any]
    chroma: dict[str, Any]

# Phase 2 Marketing Engine Schemas
class LeadCreateRequest(BaseModel):
    session_id: str | None = None
    name: str = Field(..., min_length=2, max_length=100, description="Full name of the person (required)")
    email: EmailStr = Field(..., min_length=5, max_length=255, description="Valid email address (required)")
    organization: str | None = Field(default=None, max_length=255, description="Company, college, or brand name")
    role: str | None = Field(default=None, max_length=100, description="Role or designation (e.g. HR Manager, TPO, Student)")
    phone: str | None = Field(default=None, max_length=50, description="Phone or WhatsApp number")
    message: str | None = Field(default=None, max_length=1000, description="What the person asked or wants")
    leadType: str = Field(default="general", description="One of: employer, college, sponsor, intern, general")
    source: str = Field(default="chatbot", description="Always 'chatbot' for chatbot lead submissions")
    landingPage: str | None = Field(default=None, max_length=500, description="Optional full page URL")
    consent: bool = Field(..., description="Must explicitly be True under DPDP standards")
    is_institution: bool = Field(default=False)
    # Backward-compatible optional aliases
    college: str | None = Field(default=None, max_length=255)
    notes: str | None = Field(default=None, max_length=1000)

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Alex Johnson",
                "email": "alex@company.com",
                "organization": "Acme Tech",
                "role": "HR Manager",
                "phone": "9876543210",
                "message": "Interested in posting internships on CJN.",
                "leadType": "employer",
                "source": "chatbot",
                "consent": True,
            }
        }
    }

class LeadResponse(BaseModel):
    lead_id: str
    status: str
    official_ok: bool = True
    environment: str = "DEV"
    lead_type: str = "general"
    source: str = "chatbot"
    lead_score: int
    temperature: str
    consent_recorded: bool

class AssessmentSubmitRequest(BaseModel):
    session_id: str
    path: str = Field(default="job")
    answers: dict[str, Any] = Field(..., description="Map of question IDs to answer values")

class AssessmentResultResponse(BaseModel):
    assessment_id: str
    score: int
    weakest_area: str
    strengths: list[str]
    improvements: list[str]
    coaching_summary: str
    bridge: str
    cta: dict[str, Any]
    cross_sell: dict[str, Any] | None = None

class ChallengeSubmitRequest(BaseModel):
    session_id: str
    challenge_type: str = Field(..., description="'aptitude' or 'interview'")
    question_id: str
    answer: str

class ChallengeResultResponse(BaseModel):
    challenge_id: str
    is_correct: bool | None = None
    score: int
    feedback: str
    tip: str
    bridge: str
    cta: dict[str, Any]

class ShareCardRequest(BaseModel):
    session_id: str
    nickname: str = Field(..., min_length=2, max_length=50)
    score: int | None = Field(default=None, ge=0, le=100)
    badge: str | None = None

class GamificationActivityRequest(BaseModel):
    session_id: str
    user_date: str = Field(..., description="Local user date in YYYY-MM-DD")
    activity_type: str = Field(default="daily_drill")

class ShareCardResponse(BaseModel):
    card_id: str
    nickname: str
    score: int | None = Field(default=None, ge=0, le=100)
    badge: str | None = None
    card_url: str
    invite_code: str
    invite_url: str

class AchievementCheckRequest(BaseModel):
    session_id: str
    achievements: list[dict[str, str]] = Field(default_factory=list, description="Up to 3 achievements with category and title")

class AchievementCheckResponse(BaseModel):
    total_estimated_points: int
    point_type: str
    soft_rewards: list[str]
    achievements_breakdown: list[dict[str, Any]]
    profile_summary: str
    disclaimer: str
    bridge: str
    cta: dict[str, Any]

class TeacherFlowRequest(BaseModel):
    session_id: str
    answers: dict[str, str] = Field(..., description="Responses to the 3 diagnostic questions")

class TeacherFlowResponse(BaseModel):
    executive_summary: str
    role_addressed: str
    key_pillars: list[str]
    call_to_action: str
    cta_id: str
    disclaimer: str
    bridge: str
    cta: dict[str, Any]

class DataDeletionRequest(BaseModel):
    deletion_token: str = Field(max_length=128)
    session_id: str | None = None
    email: str | None = None

class DataDeletionResponse(BaseModel):
    status: str
    deleted_records: dict[str, int]
    message: str

class ResumeCheckRequest(BaseModel):
    session_id: str | None = None
    resume_text: str = Field(..., max_length=4000)

class ResumeCheckResponse(BaseModel):
    score: int
    level: str
    word_count: int
    strengths: list[str]
    improvements: list[str]
    cta_id: str
    bridge: str

class PersonalGuideRequest(BaseModel):
    session_id: str | None = None
    role: str = Field(default="student")
    year: str | None = Field(default="final year")
    goal: str | None = Field(default="career")

class PersonalGuideResponse(BaseModel):
    title: str
    steps: list[str]
    primary_cta: dict[str, str]
    secondary_cta: dict[str, str]
    share_text: str
    bridge: str


class CopyReviewRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1500)
