"""In-memory and optional Redis-backed session state for analysis runs."""

from __future__ import annotations

import json
import uuid
from typing import Any

from backend.config import get_settings
from backend.schemas.state import AgentState, AnalyzeResponse, PortfolioHolding

_sessions: dict[str, dict[str, Any]] = {}


class SessionStore:
    def create_session(self, portfolio: list[PortfolioHolding], use_mock_data: bool, lookback_days: int) -> str:
        session_id = str(uuid.uuid4())
        _sessions[session_id] = {
            "portfolio": [p.model_dump() for p in portfolio],
            "use_mock_data": use_mock_data,
            "lookback_days": lookback_days,
            "status": "created",
        }
        return session_id

    def get(self, session_id: str) -> dict[str, Any] | None:
        settings = get_settings()
        if settings.use_redis:
            return self._redis_get(session_id)
        return _sessions.get(session_id)

    def save_result(self, session_id: str, result: AnalyzeResponse) -> None:
        payload = result.model_dump(mode="json")
        settings = get_settings()
        if settings.use_redis:
            self._redis_set(session_id, payload)
        else:
            _sessions[session_id] = payload

    def _redis_get(self, session_id: str) -> dict[str, Any] | None:
        try:
            import redis

            client = redis.from_url(get_settings().redis_url, decode_responses=True)
            raw = client.get(f"session:{session_id}")
            return json.loads(raw) if raw else None
        except Exception:
            return _sessions.get(session_id)

    def _redis_set(self, session_id: str, payload: dict[str, Any]) -> None:
        try:
            import redis

            client = redis.from_url(get_settings().redis_url, decode_responses=True)
            client.set(f"session:{session_id}", json.dumps(payload), ex=86400)
        except Exception:
            _sessions[session_id] = payload


def build_initial_state(
    session_id: str,
    portfolio: list[PortfolioHolding],
    use_mock_data: bool,
    lookback_days: int,
) -> AgentState:
    return AgentState(
        session_id=session_id,
        portfolio=portfolio,
        market_data={},
        risk_metrics={},
        sentiment_scores={},
        compliance_flags=[],
        human_approved=False,
        final_report=None,
        agent_traces=[],
        use_mock_data=use_mock_data,
        lookback_days=lookback_days,
        breach_detected=False,
    )


session_store = SessionStore()
