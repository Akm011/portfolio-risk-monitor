"""AgentOps and Azure Application Insights instrumentation."""

from __future__ import annotations

import functools
import logging
import time
from datetime import datetime, timezone
from typing import Any, Callable, TypeVar

from backend.config import get_settings

logger = logging.getLogger(__name__)
F = TypeVar("F", bound=Callable[..., Any])

_agentops_initialized = False


def init_observability() -> None:
    """Initialize AgentOps and Azure telemetry when credentials are present."""
    global _agentops_initialized
    settings = get_settings()

    if settings.agentops_api_key and not _agentops_initialized:
        try:
            import agentops

            agentops.init(api_key=settings.agentops_api_key, default_tags=["portfolio-risk-monitor"])
            _agentops_initialized = True
            logger.info("AgentOps initialized")
        except Exception as exc:
            logger.warning("AgentOps init skipped: %s", exc)

    if settings.applicationinsights_connection_string:
        try:
            from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

            FastAPIInstrumentor.instrument_app  # noqa: B018 - import side effect hook
            logger.info("Azure Application Insights connection configured")
        except Exception as exc:
            logger.warning("App Insights init skipped: %s", exc)


def record_action(agent_name: str) -> Callable[[F], F]:
    """Decorator capturing per-agent latency and optional AgentOps traces."""

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            started = time.perf_counter()
            started_at = datetime.now(timezone.utc)
            status = "success"
            summary = f"{agent_name} completed"

            try:
                result = func(*args, **kwargs)
                return result
            except Exception as exc:
                status = "error"
                summary = f"{agent_name} failed: {exc}"
                raise
            finally:
                elapsed_ms = (time.perf_counter() - started) * 1000
                ended_at = datetime.now(timezone.utc)
                logger.info("[%s] %s in %.1fms", agent_name, status, elapsed_ms)

                if _agentops_initialized:
                    try:
                        import agentops

                        agentops.record(
                            agentops.Event(
                                event_type="agent_action",
                                params={
                                    "agent_name": agent_name,
                                    "status": status,
                                    "latency_ms": elapsed_ms,
                                },
                            )
                        )
                    except Exception:
                        pass

                state = kwargs.get("state") or (args[0] if args else None)
                if isinstance(state, dict):
                    traces = list(state.get("agent_traces") or [])
                    traces.append(
                        {
                            "agent_name": agent_name,
                            "started_at": started_at,
                            "ended_at": ended_at,
                            "status": status,
                            "summary": summary,
                            "metadata": {"latency_ms": elapsed_ms},
                        }
                    )
                    state["agent_traces"] = traces

        return wrapper  # type: ignore[return-value]

    return decorator


def track_custom_event(name: str, properties: dict[str, Any] | None = None) -> None:
    logger.info("event=%s properties=%s", name, properties or {})
