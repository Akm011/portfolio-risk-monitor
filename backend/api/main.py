"""FastAPI gateway for portfolio analysis and agent orchestration."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.config import get_settings
from backend.observability.azure_insights import init_observability
from langgraph.types import Command

from backend.orchestrator.graph import compiled_graph
from backend.schemas.state import (
    AnalyzeRequest,
    AnalyzeResponse,
    ApprovalRequest,
    AgentTrace,
    ComplianceFlag,
    PortfolioHolding,
    RiskMetrics,
)
from backend.services.session_store import build_initial_state, session_store

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_observability()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


@app.get(f"{settings.api_prefix}/portfolio/sample")
def sample_portfolio() -> list[PortfolioHolding]:
    return [
        PortfolioHolding(ticker="RELIANCE.NS", quantity=10, sector="Energy", avg_cost=2450),
        PortfolioHolding(ticker="TCS.NS", quantity=15, sector="IT", avg_cost=3600),
        PortfolioHolding(ticker="HDFCBANK.NS", quantity=20, sector="Financials", avg_cost=1550),
    ]


def _normalize_state(raw: dict[str, Any]) -> dict[str, Any]:
    if "risk_metrics" in raw and raw["risk_metrics"]:
        raw["risk_metrics"] = {
            k: RiskMetrics(**v) if isinstance(v, dict) else v for k, v in raw["risk_metrics"].items()
        }
    if "compliance_flags" in raw and raw["compliance_flags"]:
        raw["compliance_flags"] = [
            ComplianceFlag(**f) if isinstance(f, dict) else f for f in raw["compliance_flags"]
        ]
    if "agent_traces" in raw and raw["agent_traces"]:
        raw["agent_traces"] = [AgentTrace(**t) if isinstance(t, dict) else t for t in raw["agent_traces"]]
    return raw


def _to_response(session_id: str, state: dict[str, Any], status: str) -> AnalyzeResponse:
    state = _normalize_state(state)
    breach = bool(state.get("breach_detected"))
    approved = bool(state.get("human_approved"))
    return AnalyzeResponse(
        session_id=session_id,
        status=status,
        human_approval_required=breach and not approved,
        compliance_flags=state.get("compliance_flags") or [],
        risk_metrics=state.get("risk_metrics") or {},
        sentiment_scores=state.get("sentiment_scores") or {},
        final_report=state.get("final_report"),
        agent_traces=state.get("agent_traces") or [],
    )


@app.post(f"{settings.api_prefix}/analyze", response_model=AnalyzeResponse)
def analyze_portfolio(request: AnalyzeRequest) -> AnalyzeResponse:
    session_id = session_store.create_session(request.portfolio, request.use_mock_data, request.lookback_days)
    initial_state = build_initial_state(
        session_id=session_id,
        portfolio=request.portfolio,
        use_mock_data=request.use_mock_data,
        lookback_days=request.lookback_days,
    )

    config = {"configurable": {"thread_id": session_id}}
    result = compiled_graph.invoke(initial_state, config=config)
    snapshot = compiled_graph.get_state(config)

    if snapshot.next:
        response = _to_response(session_id, result, "awaiting_approval")
        session_store.save_result(session_id, response)
        return response

    response = _to_response(session_id, result, "completed")
    session_store.save_result(session_id, response)
    return response


@app.post(f"{settings.api_prefix}/approve", response_model=AnalyzeResponse)
def approve_compliance(request: ApprovalRequest) -> AnalyzeResponse:
    stored = session_store.get(request.session_id)
    if not stored:
        raise HTTPException(status_code=404, detail="Session not found")

    config = {"configurable": {"thread_id": request.session_id}}
    result = compiled_graph.invoke(
        Command(resume={"approved": request.approved}),
        config=config,
    )

    status = "completed" if request.approved else "rejected"
    response = _to_response(request.session_id, result, status)
    session_store.save_result(request.session_id, response)
    return response


@app.get(f"{settings.api_prefix}/report/{{session_id}}", response_model=AnalyzeResponse)
def get_report(session_id: str) -> AnalyzeResponse:
    stored = session_store.get(session_id)
    if not stored:
        raise HTTPException(status_code=404, detail="Session not found")
    if "session_id" in stored:
        return AnalyzeResponse(**stored)
    raise HTTPException(status_code=404, detail="Report not ready")
