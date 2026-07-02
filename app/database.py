"""SQLite database setup for patient records and memory (M10, M21)."""

import sqlite3
import json
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import datetime
from contextlib import contextmanager

from app.config import settings
from app.observability.logger import logger


class Database:
    """SQLite database manager with schema management and query helpers."""

    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.db_path
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _init_schema(self):
        """Create tables if they don't exist."""
        with self._get_connection() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS patients (
                    user_id TEXT PRIMARY KEY,
                    name TEXT,
                    age INTEGER,
                    allergies TEXT DEFAULT '[]',
                    conditions TEXT DEFAULT '[]',
                    medications TEXT DEFAULT '[]',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT,
                    metadata TEXT DEFAULT '{}',
                    tokens_used INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES patients(user_id)
                );

                CREATE TABLE IF NOT EXISTS memory (
                    memory_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    memory_type TEXT NOT NULL,
                    content TEXT NOT NULL,
                    confidence REAL DEFAULT 0.7,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    ttl_days INTEGER DEFAULT 30,
                    FOREIGN KEY (user_id) REFERENCES patients(user_id)
                );

                CREATE TABLE IF NOT EXISTS audit_logs (
                    event_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    action TEXT NOT NULL,
                    model_used TEXT,
                    tokens_used INTEGER DEFAULT 0,
                    safety_checks_passed INTEGER DEFAULT 1,
                    guardrail_triggered TEXT,
                    latency_ms INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS prompt_registry (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    version TEXT NOT NULL,
                    prompt_text TEXT NOT NULL,
                    model_id TEXT,
                    status TEXT DEFAULT 'active',
                    author TEXT DEFAULT 'system',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(name, version)
                );

                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    session_id TEXT,
                    rating INTEGER CHECK(rating >= 1 AND rating <= 5),
                    comment TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE INDEX IF NOT EXISTS idx_conversations_user ON conversations(user_id);
                CREATE INDEX IF NOT EXISTS idx_conversations_session ON conversations(session_id);
                CREATE INDEX IF NOT EXISTS idx_memory_user ON memory(user_id);
                CREATE INDEX IF NOT EXISTS idx_audit_user ON audit_logs(user_id);
                CREATE INDEX IF NOT EXISTS idx_audit_time ON audit_logs(created_at);
            """)
        logger.info("Database schema initialized at {path}", path=self.db_path)

    # ---- Patient Methods ----

    def get_patient(self, user_id: str) -> Optional[Dict[str, Any]]:
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM patients WHERE user_id = ?", (user_id,)
            ).fetchone()
            if row:
                result = dict(row)
                for field in ['allergies', 'conditions', 'medications']:
                    if isinstance(result.get(field), str):
                        result[field] = json.loads(result[field])
                return result
        return None

    def upsert_patient(self, user_id: str, data: Dict[str, Any]) -> bool:
        with self._get_connection() as conn:
            for field in ['allergies', 'conditions', 'medications']:
                if field in data and isinstance(data[field], list):
                    data[field] = json.dumps(data[field])
            data['updated_at'] = datetime.utcnow().isoformat()
            data['user_id'] = user_id
            columns = ', '.join(data.keys())
            placeholders = ', '.join(['?' for _ in data])
            updates = ', '.join([f"{k}=excluded.{k}" for k in data.keys()])
            conn.execute(f"""
                INSERT INTO patients ({columns}) VALUES ({placeholders})
                ON CONFLICT(user_id) DO UPDATE SET {updates}
            """, list(data.values()))
            return True

    # ---- Conversation Methods ----

    def save_message(self, user_id: str, session_id: str, role: str, content: str, tokens: int = 0, metadata: dict = None):
        with self._get_connection() as conn:
            conn.execute(
                """INSERT INTO conversations (user_id, session_id, role, content, metadata, tokens_used)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (user_id, session_id, role, content, json.dumps(metadata or {}), tokens)
            )

    def get_conversation_history(self, session_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            rows = conn.execute(
                """SELECT role, content, created_at FROM conversations
                   WHERE session_id = ? ORDER BY created_at ASC LIMIT ?""",
                (session_id, limit)
            ).fetchall()
            return [dict(r) for r in rows]

    # ---- Memory Methods ----

    def save_memory(self, memory_id: str, user_id: str, memory_type: str, content: str, confidence: float = 0.7):
        with self._get_connection() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO memory (memory_id, user_id, memory_type, content, confidence, last_accessed)
                   VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)""",
                (memory_id, user_id, memory_type, content, confidence)
            )

    def get_relevant_memories(self, user_id: str, memory_type: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            if memory_type:
                rows = conn.execute(
                    """SELECT * FROM memory WHERE user_id = ? AND memory_type = ?
                       ORDER BY last_accessed DESC LIMIT ?""",
                    (user_id, memory_type, limit)
                ).fetchall()
            else:
                rows = conn.execute(
                    """SELECT * FROM memory WHERE user_id = ?
                       ORDER BY confidence DESC, last_accessed DESC LIMIT ?""",
                    (user_id, limit)
                ).fetchall()
            return [dict(r) for r in rows]

    def get_all_memories(self, user_id: str) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM memory WHERE user_id = ? ORDER BY created_at DESC", (user_id,)
            ).fetchall()
            return [dict(r) for r in rows]

    # ---- Audit Methods ----

    def log_audit(self, event_id: str, user_id: str, action: str, model_used: str = None,
                  tokens_used: int = 0, safety_passed: bool = True, guardrail: str = None,
                  latency_ms: int = 0):
        with self._get_connection() as conn:
            conn.execute(
                """INSERT INTO audit_logs (event_id, user_id, action, model_used, tokens_used,
                   safety_checks_passed, guardrail_triggered, latency_ms)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (event_id, user_id, action, model_used, tokens_used,
                 int(safety_passed), guardrail, latency_ms)
            )

    def get_audit_logs(self, user_id: str = None, limit: int = 50) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            if user_id:
                rows = conn.execute(
                    "SELECT * FROM audit_logs WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
                    (user_id, limit)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT ?", (limit,)
                ).fetchall()
            return [dict(r) for r in rows]

    # ---- Feedback Methods ----

    def save_feedback(self, user_id: str, session_id: str, rating: int, comment: str = None):
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO feedback (user_id, session_id, rating, comment) VALUES (?, ?, ?, ?)",
                (user_id, session_id, rating, comment)
            )

    # ---- Prompt Registry ----

    def register_prompt(self, name: str, version: str, prompt_text: str, model_id: str = None):
        with self._get_connection() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO prompt_registry (name, version, prompt_text, model_id)
                   VALUES (?, ?, ?, ?)""",
                (name, version, prompt_text, model_id)
            )


# Singleton instance
db = Database()