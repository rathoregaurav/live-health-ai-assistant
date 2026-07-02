"""Request tracing with OpenTelemetry (M12)."""

import uuid
import time
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from app.observability.logger import logger

# Context variable to hold the current trace
_current_trace: ContextVar[Optional['Trace']] = ContextVar('current_trace', default=None)


@dataclass
class Span:
    """A single span within a trace (M12)."""
    name: str
    start_time: float
    end_time: Optional[float] = None
    attributes: Dict[str, Any] = field(default_factory=dict)
    status: str = "ok"
    error: Optional[str] = None

    @property
    def duration_ms(self) -> float:
        end = self.end_time or time.time()
        return (end - self.start_time) * 1000


@dataclass
class Trace:
    """A trace representing a single request through the system (M12)."""
    trace_id: str
    name: str
    start_time: float
    spans: List[Span] = field(default_factory=list)
    attributes: Dict[str, Any] = field(default_factory=dict)

    def start_span(self, name: str, attributes: Dict[str, Any] = None) -> Span:
        span = Span(name=name, start_time=time.time(), attributes=attributes or {})
        self.spans.append(span)
        return span

    def end_span(self, span: Span, status: str = "ok", error: str = None):
        span.end_time = time.time()
        span.status = status
        span.error = error

    @property
    def total_duration_ms(self) -> float:
        return (time.time() - self.start_time) * 1000


def start_trace(name: str, attributes: Dict[str, Any] = None) -> Trace:
    """Start a new trace and set it as current."""
    trace = Trace(
        trace_id=str(uuid.uuid4()),
        name=name,
        start_time=time.time(),
        attributes=attributes or {}
    )
    _current_trace.set(trace)
    logger.debug("Trace started: {name} [{trace_id}]", name=name, trace_id=trace.trace_id)
    return trace


def get_current_trace() -> Optional[Trace]:
    """Get the current trace."""
    return _current_trace.get()


def end_trace(status: str = "ok"):
    """End the current trace and log it."""
    trace = get_current_trace()
    if trace:
        logger.info(
            "Trace ended: {name} [{trace_id}] duration={duration}ms status={status} spans={spans}",
            name=trace.name,
            trace_id=trace.trace_id,
            duration=f"{trace.total_duration_ms:.1f}",
            status=status,
            spans=len(trace.spans)
        )
        _current_trace.set(None)


def trace_method(name: str = None):
    """Decorator to trace a method call."""
    def decorator(func):
        async def async_wrapper(*args, **kwargs):
            trace = get_current_trace()
            span_name = name or func.__name__
            if trace:
                span = trace.start_span(span_name)
                try:
                    result = await func(*args, **kwargs)
                    trace.end_span(span)
                    return result
                except Exception as e:
                    trace.end_span(span, status="error", error=str(e))
                    raise
            else:
                return await func(*args, **kwargs)

        def sync_wrapper(*args, **kwargs):
            trace = get_current_trace()
            span_name = name or func.__name__
            if trace:
                span = trace.start_span(span_name)
                try:
                    result = func(*args, **kwargs)
                    trace.end_span(span)
                    return result
                except Exception as e:
                    trace.end_span(span, status="error", error=str(e))
                    raise
            else:
                return func(*args, **kwargs)

        import inspect
        if inspect.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper
    return decorator