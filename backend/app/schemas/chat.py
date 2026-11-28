from pydantic import BaseModel, Field
from typing import Any

class SessionCreateRequest(BaseModel):
    persona: str | None = Field(default="student", description="User persona")
    metadata: dict[str, Any] = Field(default_factory=dict)

class SessionResponse(BaseModel):
    session_id: str
    mode: str
    created_at: str
    persona: str | None

class ChatRequest(BaseModel):
    session_id: str | None = Field(default=None, description="Active session UUID")
    message: str = Field(..., min_length=1, max_length=1000, description="User prompt message")

class ChatResponse(BaseModel):
    session_id: str
    answer: str
    sources: list[str] = Field(default_factory=list)
    confidence: float = 0.0
    guardrail_triggered: str | None = None

class FeedbackRequest(BaseModel):
    session_id: str
    message_id: str | None = None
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
