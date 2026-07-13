"""Report Generation Agent — synthesizes agent outputs into a structured report."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from backend.observability.azure_insights import record_action
from backend.schemas.state import AgentState, ComplianceSeverity


def _risk_label(sharpe: float, volatility: float) -> str:
    if sharpe >= 1.0 and volatility < 0.25:
        return "Moderate"
    if sharpe < 0.5 or volatility >= 0.35:
        return "High"
    return "Elevated"


@record_action("report_generation")
def run_report_generation(state: AgentState) -> dict[str, Any]:
    portfolio = state["portfolio"]
    risk_metrics = state.get("risk_metrics") or {}
    sentiment_scores = state.get("sentiment_scores") or {}
    compliance_flags = state.get("compliance_flags") or []

    lines = [
        "# Portfolio Risk & Compliance Report",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Executive Summary",
    ]

    if not risk_metrics:
        lines.append("Insufficient data to compute portfolio risk metrics.")
    else:
        avg_sharpe = sum(m.sharpe_ratio for m in risk_metrics.values()) / len(risk_metrics)
        avg_vol = sum(m.volatility for m in risk_metrics.values()) / len(risk_metrics)
        health = _risk_label(avg_sharpe, avg_vol)
        lines.extend(
            [
                f"- Portfolio health: **{health}**",
                f"- Average Sharpe ratio: {avg_sharpe:.2f}",
                f"- Average annualized volatility: {avg_vol:.2%}",
                f"- Holdings analyzed: {len(portfolio)}",
            ]
        )

    lines.extend(["", "## Position Risk Metrics", ""])
    for ticker, metrics in risk_metrics.items():
        sentiment = sentiment_scores.get(ticker, 0.0)
        lines.extend(
            [
                f"### {ticker}",
                f"- VaR (95%): {metrics.var_95:.2%}",
                f"- Sharpe: {metrics.sharpe_ratio:.2f}",
                f"- Max drawdown: {metrics.max_drawdown:.2%}",
                f"- Volatility: {metrics.volatility:.2%}",
                f"- Position value: ₹{metrics.position_value:,.2f}",
                f"- News sentiment: {sentiment:+.2f}",
                "",
            ]
        )

    lines.extend(["## Compliance Review", ""])
    if not compliance_flags:
        lines.append("No compliance issues detected.")
    else:
        for flag in compliance_flags:
            lines.append(f"- [{flag.severity.value.upper()}] {flag.rule_id}: {flag.message}")

    breaches = [f for f in compliance_flags if f.severity == ComplianceSeverity.BREACH]
    if breaches:
        lines.extend(
            [
                "",
                "## Action Required",
                "Compliance breaches detected. Human review was required before report release.",
            ]
        )

    return {"final_report": "\n".join(lines)}
