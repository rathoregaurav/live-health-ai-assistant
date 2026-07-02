"""FastAPI routes for the HealthAI Assistant (M2)."""

import uuid
from fastapi import APIRouter, HTTPException, Depends
from app.models import ChatRequest, ChatResponse
from app.agents.supervisor import agent_supervisor
from app.database import db
from app.memory.patient_memory import patient_memory
from app.observability.metrics import metrics_store
from app.observability.logger import logger
from app.config import settings

router = APIRouter()


@router.get("/health")
async def health():
    """Health check endpoint (M15)."""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "model": settings.llm_model,
        "has_groq_key": settings.has_groq_key,
        "vector_store_chunks": 0,  # Will be populated from vector_store
        "total_requests": metrics_store.total_requests,
    }


@router.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint (M2, M19)."""
    session_id = request.session_id or f"session_{uuid.uuid4().hex[:12]}"

    # Get conversation history if available
    history = None
    if session_id:
        history = db.get_conversation_history(session_id)

    # Process through agent supervisor
    response = await agent_supervisor.process(
        user_id=request.user_id,
        session_id=session_id,
        message=request.message,
        conversation_history=history,
    )

    logger.info(
        "Chat: user={user} session={session} tokens={tokens} cost=${cost}",
        user=request.user_id,
        session=session_id,
        tokens=response.tokens_used,
        cost=f"{response.cost_estimate:.6f}"
    )

    return response


@router.post("/api/feedback")
async def feedback(user_id: str, session_id: str, rating: int, comment: str = None):
    """Collect user feedback on responses (M19)."""
    if rating < 1 or rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    db.save_feedback(user_id, session_id, rating, comment)
    logger.info("Feedback: user={user} rating={rating}", user=user_id, rating=rating)
    return {"status": "thank_you"}


@router.get("/api/patient/{user_id}")
async def get_patient_info(user_id: str):
    """Get patient information and memories (M10)."""
    context = patient_memory.get_patient_context(user_id)
    return context


@router.get("/api/audit/{user_id}")
async def get_audit_logs(user_id: str, limit: int = 20):
    """Get audit logs for a user (M21)."""
    logs = db.get_audit_logs(user_id, limit)
    return {"logs": logs, "total": len(logs)}


@router.get("/api/metrics")
async def get_metrics():
    """Get system metrics (M12)."""
    return metrics_store.get_summary()


@router.get("/api/memory/{user_id}")
async def get_memory(user_id: str):
    """Get all stored memories for a user (M10)."""
    memories = db.get_all_memories(user_id)
    return {"user_id": user_id, "memories": memories, "total": len(memories)}