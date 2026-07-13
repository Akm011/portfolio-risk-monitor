"""Pydantic models and AgentState schema for the multi-agent pipeline."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Optional

import pandas as pd
from pydantic import BaseModel, Field
from typing_extensions import TypedDict


class PortfolioHolding(BaseModel):
    ticker: str = Field(..., description="Stock symbol, e.g. RELIANCE.NS")
    quantity: float = Field(..., gt=0)
    sector: str = Field(default="Unknown")
    avg_cost: Optional[float] = None


class RiskMetrics(BaseModel):
    ticker: str
    var_95: float = Field(..., description="95% Value at Risk (daily)")
    sharpe_ratio: float
    max_drawdown: float
    volatility: float
    current_price: float
    position_value: float


class ComplianceSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    BREACH = "breach"


class ComplianceFlag(BaseModel):
    rule_id: str
    ticker: Optional[str] = None
    message: str
    severity: ComplianceSeverity
    threshold: Optional[float] = None
    actual_value: Optional[float] = None


class AgentTrace(BaseModel):
    agent_name: str
    started_at: datetime
    ended_at: datetime
    status: str
    summary: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class AnalyzeRequest(BaseModel):
    portfolio: list[PortfolioHolding]
    use_mock_data: bool = False
    lookback_days: int = Field(default=252, ge=30, le=730)


class AnalyzeResponse(BaseModel):
    session_id: str
    status: str
    human_approval_required: bool = False
    compliance_flags: list[ComplianceFlag] = Field(default_factory=list)
    risk_metrics: dict[str, RiskMetrics] = Field(default_factory=dict)
    sentiment_scores: dict[str, float] = Field(default_factory=dict)
    final_report: Optional[str] = None
    agent_traces: list[AgentTrace] = Field(default_factory=list)


class ApprovalRequest(BaseModel):
    session_id: str
    approved: bool
    reviewer_note: Optional[str] = None


class AgentState(TypedDict, total=False):
    """LangGraph shared state passed between agent nodes."""

    session_id: str
    portfolio: list[PortfolioHolding]
    market_data: dict[str, pd.DataFrame]
    risk_metrics: dict[str, RiskMetrics]
    sentiment_scores: dict[str, float]
    compliance_flags: list[ComplianceFlag]
    human_approved: bool
    final_report: Optional[str]
    agent_traces: list[AgentTrace]
    use_mock_data: bool
    lookback_days: int
    breach_detected: bool
