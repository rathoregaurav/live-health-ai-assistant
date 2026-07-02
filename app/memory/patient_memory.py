"""Patient memory system for storing and retrieving context (M10)."""

import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from app.database import db
from app.observability.logger import logger


class PatientMemory:
    """Memory system for storing patient context across sessions (M10)."""

    def get_patient_context(self, user_id: str) -> Dict[str, Any]:
        """Get comprehensive patient context including profile and memories."""
        patient = db.get_patient(user_id)
        memories = db.get_relevant_memories(user_id)

        context = {
            "patient_info": patient or {},
            "memories": memories,
            "summary": self._build_summary(patient, memories),
        }
        return context

    def _build_summary(self, patient: Optional[Dict], memories: List[Dict]) -> str:
        """Build a natural language summary of patient context."""
        parts = []

        if patient:
            name = patient.get("name", "the patient")
            parts.append(f"Patient: {name}")
            if patient.get("age"):
                parts.append(f"Age: {patient['age']}")

            allergies = patient.get("allergies", [])
            if allergies:
                parts.append(f"Allergies: {', '.join(allergies)}")

            conditions = patient.get("conditions", [])
            if conditions:
                parts.append(f"Conditions: {', '.join(conditions)}")

        preference_memories = [m for m in memories if m.get("memory_type") == "preference"]
        for mem in preference_memories:
            parts.append(f"Preference: {mem['content']}")

        return " | ".join(parts) if parts else "No prior context for this patient."

    def update_patient_info(self, user_id: str, **kwargs):
        """Update patient profile information."""
        existing = db.get_patient(user_id) or {}
        existing.update(kwargs)
        db.upsert_patient(user_id, existing)
        logger.info("Updated patient info for {user}", user=user_id)

    def store_memory(self, user_id: str, memory_type: str, content: str, confidence: float = 0.7):
        """Store a memory entry."""
        memory_id = f"mem_{uuid.uuid4().hex[:12]}"
        db.save_memory(memory_id, user_id, memory_type, content, confidence)
        logger.info("Stored {type} memory for {user}: {content}",
                    type=memory_type, user=user_id, content=content[:50])

    def get_relevant_memories(self, user_id: str, memory_type: str = None, limit: int = 10) -> List[Dict]:
        """Get relevant memories for a user."""
        return db.get_relevant_memories(user_id, memory_type, limit)


patient_memory = PatientMemory()