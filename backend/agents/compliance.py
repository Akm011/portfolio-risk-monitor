"""Compliance Agent — position limits, sector exposure, regulatory flags."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from backend.config import get_settings
from backend.observability.azure_insights import record_action
from backend.schemas.state import AgentState, ComplianceFlag, ComplianceSeverity


@record_action("compliance")
def run_compliance_check(state: AgentState) -> dict[str, Any]:
    settings = get_settings()
    portfolio = state["portfolio"]
    risk_metrics = state.get("risk_metrics") or {}

    total_value = sum(m.position_value for m in risk_metrics.values()) or 1.0
    sector_values: dict[str, float] = defaultdict(float)
    flags: list[ComplianceFlag] = []

    for holding in portfolio:
        ticker = holding.ticker.upper()
        metrics = risk_metrics.get(ticker)
        if not metrics:
            continue

        weight_pct = (metrics.position_value / total_value) * 100
        sector_values[holding.sector] += metrics.position_value

        if weight_pct > settings.max_position_pct:
            flags.append(
                ComplianceFlag(
                    rule_id="MAX_POSITION_WEIGHT",
                    ticker=ticker,
                    message=f"{ticker} exceeds max single-position limit",
                    severity=ComplianceSeverity.BREACH,
                    threshold=settings.max_position_pct,
                    actual_value=round(weight_pct, 2),
                )
            )

        if metrics.var_95 < -0.05:
            flags.append(
                ComplianceFlag(
                    rule_id="VAR_LIMIT",
                    ticker=ticker,
                    message=f"{ticker} daily VaR exceeds internal threshold",
                    severity=ComplianceSeverity.WARNING,
                    threshold=-0.05,
                    actual_value=round(metrics.var_95, 4),
                )
            )

    for sector, value in sector_values.items():
        sector_pct = (value / total_value) * 100
        if sector_pct > settings.max_sector_pct:
            flags.append(
                ComplianceFlag(
                    rule_id="MAX_SECTOR_EXPOSURE",
                    message=f"Sector '{sector}' exceeds concentration limit",
                    severity=ComplianceSeverity.BREACH,
                    threshold=settings.max_sector_pct,
                    actual_value=round(sector_pct, 2),
                )
            )

    breach_detected = any(f.severity == ComplianceSeverity.BREACH for f in flags)
    return {
        "compliance_flags": flags,
        "breach_detected": breach_detected,
        "human_approved": False if breach_detected else True,
    }
