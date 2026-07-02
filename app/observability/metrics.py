"""Cost tracking and metrics (M12, M20)."""

import time
from dataclasses import dataclass, field
from typing import Dict, Any
from app.config import settings
from app.observability.logger import logger


@dataclass
class CostTracker:
    """Track token usage and cost per request (M20)."""
    input_tokens: int = 0
    output_tokens: int = 0
    start_time: float = field(default_factory=time.time)

    def add_input_tokens(self, count: int):
        self.input_tokens += count

    def add_output_tokens(self, count: int):
        self.output_tokens += count

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    @property
    def estimated_cost(self) -> float:
        input_cost = (self.input_tokens / 1000) * settings.cost_per_1k_input_tokens
        output_cost = (self.output_tokens / 1000) * settings.cost_per_1k_output_tokens
        return round(input_cost + output_cost, 6)

    @property
    def latency_ms(self) -> float:
        return (time.time() - self.start_time) * 1000

    def log(self):
        logger.info(
            "Cost: tokens={total} (in={in_tok}/out={out_tok}) cost=${cost} latency={latency}ms",
            total=self.total_tokens,
            in_tok=self.input_tokens,
            out_tok=self.output_tokens,
            cost=f"{self.estimated_cost:.6f}",
            latency=f"{self.latency_ms:.1f}"
        )


# Global metrics store
class MetricsStore:
    """Simple in-memory metrics aggregation."""

    def __init__(self):
        self.total_requests = 0
        self.total_tokens = 0
        self.total_cost = 0.0
        self.errors = 0
        self.guardrail_blocks = 0

    def record_request(self, tokens: int, cost: float, error: bool = False, blocked: bool = False):
        self.total_requests += 1
        self.total_tokens += tokens
        self.total_cost += cost
        if error:
            self.errors += 1
        if blocked:
            self.guardrail_blocks += 1

    def get_summary(self) -> Dict[str, Any]:
        return {
            "total_requests": self.total_requests,
            "total_tokens": self.total_tokens,
            "total_cost": round(self.total_cost, 4),
            "errors": self.errors,
            "guardrail_blocks": self.guardrail_blocks,
            "avg_tokens_per_request": round(self.total_tokens / max(self.total_requests, 1)),
            "avg_cost_per_request": round(self.total_cost / max(self.total_requests, 1), 6),
        }


metrics_store = MetricsStore()