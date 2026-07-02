"""Pydantic models for the HealthAI Assistant (M1 - typed schemas)."""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class MessageRole(str, Enum):
    user = "user"
    assistant = "assistant"
    system = "system"
    tool = "tool"


class ChatRequest(BaseModel):
    """Incoming chat request from user (M2 - API boundary validation)."""
    message: str = Field(..., min_length=1, max_length=2000)
    user_id: str = Field(..., min_length=1, max_length=100)
    session_id: Optional[str] = None
    conversation_history: Optional[List[Dict[str, str]]] = None

    @field_validator('message')
    @classmethod
    def sanitize_message(cls, v: str) -> str:
        """Basic input sanitization (M13 - security)."""
        return v.strip()


class ChatResponse(BaseModel):
    """Structured response from the AI (M4 - structured outputs)."""
    response: str = Field(..., description="AI response text")
    citations: List[str] = Field(default_factory=list, description="Source references")
    disclaimer: Optional[str] = "This information is for educational purposes. Consult a healthcare professional."
    model_used: str = Field(default="mixtral-8x7b-32768")
    latency_ms: int = 0
    tokens_used: int = 0
    cost_estimate: float = 0.0
    requires_human: bool = False


class ToolCall(BaseModel):
    """Represents an LLM tool call (M8 - tool calling)."""
    name: str
    arguments: Dict[str, Any]
    tool_call_id: str


class ToolResult(BaseModel):
    """Result from executing a tool (M8)."""
    tool_call_id: str
    output: str
    success: bool = True
    error: Optional[str] = None


class AgentState(BaseModel):
    """State maintained throughout an agent conversation (M7)."""
    user_id: str
    session_id: str
    messages: List[Dict[str, Any]] = []
    tool_call_history: List[Dict[str, Any]] = []
    iteration_count: int = 0
    context: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class MemoryEntry(BaseModel):
    """A single memory entry for patient context (M10)."""
    memory_id: str
    user_id: str
    memory_type: str = Field(..., pattern="^(preference|fact|event|medical_history)$")
    content: str
    confidence: float = Field(default=0.7, ge=0.0, le=1.0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_accessed: datetime = Field(default_factory=datetime.utcnow)
    ttl_days: int = 30


class AuditLog(BaseModel):
    """Audit log entry for compliance (M21 - enterprise)."""
    event_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    user_id: str
    action: str
    model_used: str
    tokens_used: int
    safety_checks_passed: bool
    guardrail_triggered: Optional[str] = None
    latency_ms: int


class GuardrailResult(BaseModel):
    """Result from guardrail checks (M13)."""
    passed: bool = True
    risk_score: float = 0.0
    flagged_patterns: List[str] = Field(default_factory=list)
    should_block: bool = False
    block_reason: Optional[str] = None
    disclaimer_needed: bool = False