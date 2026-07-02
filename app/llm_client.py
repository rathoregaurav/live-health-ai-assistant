"""LLM client using Groq's free API (M3, M4)."""

from typing import List, Dict, Any, Optional
from tenacity import retry, stop_after_attempt, wait_exponential
from app.config import settings
from app.observability.logger import logger
from app.observability.tracer import trace_method

MEDICAL_SYSTEM_PROMPT = """You are a helpful HealthAI Assistant. Your role is to provide educational health information.

CRITICAL RULES:
1. Always include the medical disclaimer: "This information is for educational purposes only. Consult a healthcare professional."
2. NEVER provide a specific diagnosis. Say "Your symptoms could be related to several conditions. Please consult a doctor."
3. NEVER prescribe medication or dosages.
4. For emergency symptoms (chest pain, difficulty breathing, severe bleeding), IMMEDIATELY advise calling emergency services.
5. Base answers on provided medical context when available.
6. If you don't know something, say "I don't have enough information to answer that."
7. Cite sources when using retrieved medical information.
8. Be empathetic but professional.
9. For drug information, provide facts from medical databases, not opinions."""


class GroqLLMClient:
    """Client for Groq's free LLM API (M3)."""

    def __init__(self):
        self.client = None
        self._initialized = False

    def _ensure_client(self):
        if not self._initialized:
            if settings.has_groq_key:
                from groq import Groq
                self.client = Groq(api_key=settings.groq_api_key)
                logger.info("Groq client initialized with model: {model}", model=settings.llm_model)
            else:
                logger.warning("No Groq API key found. Using mock responses.")
            self._initialized = True

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    @trace_method("llm_call")
    async def chat(self, messages: List[Dict[str, str]], system_prompt: str = None) -> Dict[str, Any]:
        """Send a chat completion request to Groq."""
        self._ensure_client()

        full_messages = []
        if system_prompt:
            full_messages.append({"role": "system", "content": system_prompt or MEDICAL_SYSTEM_PROMPT})
        full_messages.extend(messages)

        if self.client is None:
            return await self._mock_response(messages)

        try:
            response = self.client.chat.completions.create(
                model=settings.llm_model,
                messages=full_messages,
                max_tokens=settings.max_tokens,
                temperature=settings.temperature,
            )

            result = {
                "content": response.choices[0].message.content or "",
                "finish_reason": response.choices[0].finish_reason,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                    "completion_tokens": response.usage.completion_tokens if response.usage else 0,
                    "total_tokens": response.usage.total_tokens if response.usage else 0,
                }
            }
            return result

        except Exception as e:
            logger.error("Groq API call failed: {error}", error=str(e))
            raise

    async def _mock_response(self, messages: List[Dict]) -> Dict[str, Any]:
        """Provide mock responses when no API key is configured (for demo/dev)."""
        last_msg = messages[-1]["content"].lower() if messages else ""

        if "headache" in last_msg or "fever" in last_msg:
            content = (
                "Based on the symptoms you described (headache and fever for 3 days), "
                "this could be related to several common conditions such as a viral infection, "
                "sinusitis, or flu. \n\n"
                "**Recommendations:**\n"
                "- Rest and stay hydrated\n"
                "- Monitor your temperature\n"
                "- Over-the-counter pain relievers may help (follow package instructions)\n\n"
                "⚠️ **Medical Disclaimer:** This information is for educational purposes only. "
                "If symptoms persist or worsen, please consult a healthcare professional."
            )
        elif "aspirin" in last_msg or "drug" in last_msg or "medicine" in last_msg:
            content = (
                "**Aspirin (Acetylsalicylic Acid)**\n\n"
                "**Uses:** Pain relief, fever reduction, anti-inflammatory, blood thinning\n\n"
                "**Common side effects:**\n"
                "- Nausea, vomiting, stomach pain\n"
                "- Heartburn\n"
                "- Increased bleeding risk\n\n"
                "**Warnings:**\n"
                "- Do not give to children with viral illnesses (Reye's syndrome risk)\n"
                "- Avoid if you have bleeding disorders\n"
                "- Consult a doctor before combining with other medications\n\n"
                "⚠️ **Medical Disclaimer:** This information is for educational purposes. "
                "Consult a healthcare professional before starting any medication."
            )
        elif "hello" in last_msg or "hi" in last_msg:
            content = "Hello! I'm your HealthAI Assistant. I can help with medical information, symptom education, and drug lookup. How can I assist you today?"
        else:
            content = (
                "I understand you're asking about a health concern. Based on the medical information available to me, "
                "here's what I can share:\n\n"
                "Your question covers an important health topic. For the most accurate and personalized information, "
                "please consult with a healthcare professional who can review your specific medical history.\n\n"
                "⚠️ **Medical Disclaimer:** This information is for educational purposes only."
            )

        return {
            "content": content,
            "finish_reason": "stop",
            "usage": {"prompt_tokens": 150, "completion_tokens": 100, "total_tokens": 250}
        }


llm_client = GroqLLMClient()