"""Script to seed the medical knowledge base and sample patient data (M6, M10)."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from app.rag.medical_rag import medical_rag
from app.database import db
from app.seed_data.medical_knowledge import MEDICAL_DOCUMENTS
from app.observability.logger import logger


def seed_medical_knowledge():
    """Index medical documents into the RAG system."""
    settings.ensure_dirs()
    logger.info("Seeding medical knowledge base with {n} documents...", n=len(MEDICAL_DOCUMENTS))
    
    # Create FAISS index directory
    Path(settings.vector_db_path).mkdir(parents=True, exist_ok=True)
    
    count = medical_rag.ingest_documents(MEDICAL_DOCUMENTS)
    logger.info("✅ Seeded {n} chunks into the vector store", n=count)


def seed_sample_patients():
    """Create sample patient records with memories."""
    patients = [
        {
            "user_id": "patient_001",
            "name": "John Smith",
            "age": 45,
            "allergies": ["Penicillin", "Pollen"],
            "conditions": ["Hypertension", "Type 2 Diabetes"],
            "medications": ["Lisinopril 10mg", "Metformin 500mg"]
        },
        {
            "user_id": "patient_002",
            "name": "Sarah Johnson",
            "age": 32,
            "allergies": ["Peanuts", "Shellfish"],
            "conditions": ["Asthma"],
            "medications": ["Albuterol inhaler as needed"]
        },
        {
            "user_id": "patient_003",
            "name": "Michael Chen",
            "age": 58,
            "allergies": ["Sulfa drugs"],
            "conditions": ["Osteoarthritis", "GERD"],
            "medications": ["Omeprazole 20mg", "Acetaminophen as needed"]
        },
    ]
    
    for patient in patients:
        existing = db.get_patient(patient["user_id"])
        if existing:
            logger.info("Patient {user} already exists, skipping", user=patient["user_id"])
        else:
            db.upsert_patient(patient["user_id"], patient)
            logger.info("✅ Created patient: {name} ({user})", name=patient["name"], user=patient["user_id"])
    
    # Store sample memories
    memories = [
        ("patient_001", "preference", "Prefers generic medications when available", 0.8),
        ("patient_001", "fact", "Has difficulty swallowing large pills", 0.9),
        ("patient_002", "preference", "Prefers online consultations", 0.7),
        ("patient_002", "medical_history", "Had pneumonia in 2023", 0.85),
        ("patient_003", "fact", "Takes medication with breakfast daily", 0.75),
    ]
    
    import uuid
    for user_id, mem_type, content, confidence in memories:
        mem_id = f"mem_{uuid.uuid4().hex[:12]}"
        db.save_memory(mem_id, user_id, mem_type, content, confidence)
        logger.info("✅ Stored memory for {user}: {content}", user=user_id, content=content[:50])


if __name__ == "__main__":
    seed_medical_knowledge()
    seed_sample_patients()
    logger.info("🎉 Seeding complete! You can now run: uvicorn app.main:app --reload --port 8000")