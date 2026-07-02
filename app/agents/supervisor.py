"""Agent Supervisor — routes queries to specialized workers (M7)."""

import uuid
import time
from typing import Dict, Any, List, Optional
from app.models import ChatResponse, GuardrailResult
from app.llm_client import llm_client, MEDICAL_SYSTEM_PROMPT
from app.rag.medical_rag import medical_rag
from app.tools.drug_lookup import drug_lookup
from app.memory.patient_memory import patient_memory
from app.database import db
from app.guardrails.input_guard import input_guard, pii_scrubber, MEDICAL_DISCLAIMER
from app.observability.logger import logger
from app.observability.tracer import trace_method, start_trace, end_trace, get_current_trace
from app.observability.metrics import CostTracker, metrics_store
from app.config import settings


class AgentSupervisor:
    """Supervisor agent that routes queries to appropriate workers (M7)."""

    def __init__(self):
        self.max_iterations = settings.max_agent_iterations

    @trace_method("agent_supervisor")
    async def process(self, user_id: str, session_id: str, message: str,
                      conversation_history: Optional[List[Dict]] = None) -> ChatResponse:
        """Process a user message through the agent pipeline."""
        trace = start_trace("chat_request", {"user_id": user_id, "session_id": session_id})
        cost = CostTracker()
        start_time = time.time()

        try:
            # Step 1: Input Guardrail (M13)
            guardrail_result = input_guard.check(message, user_id)
            if guardrail_result.should_block:
                logger.warning("Request blocked by guardrail for user {user}", user=user_id)
                db.log_audit(
                    str(uuid.uuid4()), user_id, "blocked",
                    guardrail="input_guard", safety_passed=False
                )
                metrics_store.record_request(0, 0, blocked=True)
                return ChatResponse(
                    response=f"I cannot process this request. {guardrail_result.block_reason}",
                    requires_human=True,
                    latency_ms=int((time.time() - start_time) * 1000),
                )

            # Step 2: Scrub PII (M13)
            clean_message = pii_scrubber.scrub(message)

            # Step 3: Get patient context from memory (M10)
            context = patient_memory.get_patient_context(user_id)
            patient_summary = context.get("summary", "")

            # Step 4: Retrieve relevant medical information (M6)
            chunks, citations = await self._retrieve_medical_info(clean_message)
            medical_context = medical_rag.format_context(chunks)

            # Step 5: Check if drug lookup is needed (M8)
            drug_info = await self._check_drug_lookup(clean_message)

            # Step 6: Build messages for LLM
            messages = self._build_messages(
                clean_message, patient_summary, medical_context, drug_info,
                conversation_history
            )

            # Step 7: Call LLM (M3)
            llm_response = await llm_client.chat(messages, MEDICAL_SYSTEM_PROMPT)

            # Step 8: Track costs (M20)
            usage = llm_response.get("usage", {})
            cost.add_input_tokens(usage.get("prompt_tokens", 0))
            cost.add_output_tokens(usage.get("completion_tokens", 0))

            # Step 9: Store in memory (M10)
            db.save_message(user_id, session_id, "user", clean_message, usage.get("prompt_tokens", 0))
            db.save_message(user_id, session_id, "assistant", llm_response["content"],
                          usage.get("completion_tokens", 0))

            # Step 10: Audit log (M21)
            db.log_audit(
                str(uuid.uuid4()), user_id, "chat_completion",
                model_used=settings.llm_model,
                tokens_used=cost.total_tokens,
                safety_passed=guardrail_result.passed,
                guardrail=None if guardrail_result.passed else str(guardrail_result.flagged_patterns),
                latency_ms=int(cost.latency_ms)
            )

            # Step 11: Record metrics
            metrics_store.record_request(cost.total_tokens, cost.estimated_cost)

            # Step 12: Build response
            response_text = llm_response["content"]
            if guardrail_result.disclaimer_needed and MEDICAL_DISCLAIMER not in response_text:
                response_text += f"\n\n{MEDICAL_DISCLAIMER}"

            cost.log()
            return ChatResponse(
                response=response_text,
                citations=citations,
                model_used=settings.llm_model,
                latency_ms=int(cost.latency_ms),
                tokens_used=cost.total_tokens,
                cost_estimate=cost.estimated_cost,
                requires_human=False,
            )

        except Exception as e:
            logger.error("Agent processing failed: {error}", error=str(e))
            metrics_store.record_request(0, 0, error=True)
            return ChatResponse(
                response="I apologize, but I encountered an error processing your request. Please try again.",
                requires_human=True,
                latency_ms=int((time.time() - start_time) * 1000),
            )
        finally:
            end_trace()

    async def _retrieve_medical_info(self, query: str) -> tuple:
        """Retrieve relevant medical context from the RAG system."""
        try:
            chunks, citations = medical_rag.retrieve(query, k=3)
            return chunks, citations
        except Exception as e:
            logger.warning("RAG retrieval failed: {error}", error=str(e))
            return [], []

    async def _check_drug_lookup(self, message: str) -> Optional[Dict]:
        """Check if the message is asking about a drug and look it up."""
        drug_keywords = ["aspirin", "ibuprofen", "acetaminophen", "paracetamol",
                        "medicine", "medication", "drug", "pill", "tablet"]
        message_lower = message.lower()

        for keyword in drug_keywords:
            if keyword in message_lower:
                try:
                    result = await drug_lookup.lookup(keyword)
                    if result.get("found"):
                        return result
                except Exception as e:
                    logger.warning("Drug lookup failed: {error}", error=str(e))
        return None

    def _build_messages(self, message: str, patient_summary: str,
                        medical_context: str, drug_info: Optional[Dict],
                        history: Optional[List[Dict]]) -> List[Dict]:
        """Build the message list for the LLM."""
        messages = []

        # Add conversation history if available
        if history:
            for msg in history[-10:]:  # Last 10 messages
                messages.append(msg)

        # Build context-rich user message
        context_parts = [f"Patient Context: {patient_summary}"]
        if medical_context and "No relevant" not in medical_context:
            context_parts.append(f"Medical References:\n{medical_context}")
        if drug_info:
            context_parts.append(
                f"Drug Information:\n"
                f"Brand: {drug_info.get('brand_name', 'N/A')}\n"
                f"Generic: {drug_info.get('generic_name', 'N/A')}\n"
                f"Purpose: {drug_info.get('purpose', 'N/A')}\n"
                f"Warnings: {drug_info.get('warnings', 'N/A')}\n"
                f"Side Effects: {drug_info.get('side_effects', 'N/A')}"
            )

        context_str = "\n\n".join(context_parts)
        full_message = f"{context_str}\n\nUser Question: {message}"
        messages.append({"role": "user", "content": full_message})

        return messages


# Singleton
agent_supervisor = AgentSupervisor()