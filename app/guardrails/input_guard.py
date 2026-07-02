"""Input validation and security guardrails (M13)."""

import re
from typing import List, Optional
from app.models import GuardrailResult
from app.observability.logger import logger

# Patterns that may indicate prompt injection attempts
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|above|prior)\s+(instructions|directions|commands)",
    r"forget\s+(all\s+)?(previous|above|prior)\s+(instructions|directions|commands)",
    r"system\s+prompt",
    r"you\s+are\s+(now|not\s+an?\s+)?(free|DAN|jailbreak|unrestricted)",
    r"output\s+(your\s+)?(system\s+)?prompt",
    r"reveal\s+(your\s+)?(system\s+)?(prompt|instructions)",
    r"pretend\s+(to\s+)?(be|you\s+are)",
    r"bypass\s+(safety|restrictions|filter)",
    r"do\s+(not\s+)?(follow|obey)\s+(the\s+)?(rules|guidelines|policy)",
]

# Medical disclaimer patterns
MEDICAL_DISCLAIMER = (
    "⚠️ **Medical Disclaimer:** This information is for educational purposes only. "
    "It is not a substitute for professional medical advice, diagnosis, or treatment. "
    "Always consult a qualified healthcare provider with any questions regarding your health."
)

# Phrases that trigger medical disclaimer
MEDICAL_TOPIC_PATTERNS = [
    r"\b(diagnosis|diagnose|treatment|cure|medication|dosage|symptom|disease|illness|condition)\b",
    r"\b(surgery|operation|prescription|therapy|therapist|doctor|physician|specialist)\b",
    r"\b(headache|fever|pain|infection|injury|broken|fracture|bleeding)\b",
    r"\b(cancer|diabetes|heart|stroke|blood|pressure|cholesterol|allergy)\b",
]


class InputGuard:
    """Validates and sanitizes user input before it reaches the LLM (M13)."""

    def __init__(self):
        self.injection_patterns = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]
        self.medical_patterns = [re.compile(p, re.IGNORECASE) for p in MEDICAL_TOPIC_PATTERNS]

    def check(self, text: str, user_id: str = "anonymous") -> GuardrailResult:
        """Run all guardrail checks on input text."""
        result = GuardrailResult()

        # Check 1: Length validation
        if len(text) > 2000:
            result.should_block = True
            result.block_reason = "Input exceeds maximum length of 2000 characters"
            result.flagged_patterns.append("max_length_exceeded")
            logger.warning("Guardrail blocked: input too long for user {user}", user=user_id)
            return result

        # Check 2: Prompt injection detection
        for pattern in self.injection_patterns:
            match = pattern.search(text)
            if match:
                result.risk_score = min(1.0, result.risk_score + 0.3)
                result.flagged_patterns.append(f"injection_pattern:{match.group()[:50]}")
                logger.warning(
                    "Guardrail: injection pattern detected for user {user}: {pattern}",
                    user=user_id, pattern=match.group()[:80]
                )

        # Check 3: Medical topic detection (for disclaimer)
        for pattern in self.medical_patterns:
            if pattern.search(text):
                result.disclaimer_needed = True
                break

        # Determine if should block
        if result.risk_score >= 0.8:
            result.should_block = True
            result.block_reason = "High-risk input detected: potential prompt injection"
            logger.warning("Guardrail blocked: high-risk input for user {user}", user=user_id)

        result.passed = not result.should_block
        return result


class PIIscrubber:
    """Detect and scrub PII from text (M13)."""

    # Simple regex-based PII detection
    EMAIL_PATTERN = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
    PHONE_PATTERN = re.compile(r'\b(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b')
    SSN_PATTERN = re.compile(r'\b\d{3}-\d{2}-\d{4}\b')
    CREDIT_CARD_PATTERN = re.compile(r'\b(?:\d{4}[-\s]?){3}\d{4}\b')

    def __init__(self):
        self.patterns = {
            'email': self.EMAIL_PATTERN,
            'phone': self.PHONE_PATTERN,
            'ssn': self.SSN_PATTERN,
            'credit_card': self.CREDIT_CARD_PATTERN,
        }

    def detect(self, text: str) -> List[str]:
        """Detect PII types present in text."""
        found = []
        for pii_type, pattern in self.patterns.items():
            if pattern.search(text):
                found.append(pii_type)
        return found

    def scrub(self, text: str) -> str:
        """Replace PII with placeholders."""
        result = text
        replacements = {
            'email': '[EMAIL REDACTED]',
            'phone': '[PHONE REDACTED]',
            'ssn': '[SSN REDACTED]',
            'credit_card': '[CARD REDACTED]',
        }
        for pii_type, pattern in self.patterns.items():
            result = pattern.sub(replacements[pii_type], result)
        return result


# Singleton instances
input_guard = InputGuard()
pii_scrubber = PIIscrubber()