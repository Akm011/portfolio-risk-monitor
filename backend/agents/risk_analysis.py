"""Risk Analysis Agent — VaR, Sharpe ratio, max drawdown, volatility."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from backend.observability.azure_insights import record_action
from backend.schemas.state import AgentState, PortfolioHolding, RiskMetrics


def _compute_metrics(ticker: str, prices: pd.Series, quantity: float, confidence: float) -> RiskMetrics:
    returns = prices.pct_change().dropna()
    if returns.empty:
        raise ValueError(f"Insufficient return history for {ticker}")

    var_95 = float(np.percentile(returns, (1 - confidence) * 100))
    volatility = float(returns.std() * np.sqrt(252))
    sharpe = float((returns.mean() * 252) / (returns.std() * np.sqrt(252) + 1e-9))

    cumulative = (1 + returns).cumprod()
    rolling_max = cumulative.cummax()
    drawdown = (cumulative / rolling_max) - 1
    max_drawdown = float(drawdown.min())

    current_price = float(prices.iloc[-1])
    position_value = current_price * quantity

    return RiskMetrics(
        ticker=ticker,
        var_95=var_95,
        sharpe_ratio=sharpe,
        max_drawdown=max_drawdown,
        volatility=volatility,
        current_price=current_price,
        position_value=position_value,
    )


@record_action("risk_analysis")
def run_risk_analysis(state: AgentState) -> dict[str, Any]:
    portfolio: list[PortfolioHolding] = state["portfolio"]
    market_data = state.get("market_data") or {}

    from backend.config import get_settings

    settings = get_settings()
    risk_metrics: dict[str, RiskMetrics] = {}

    for holding in portfolio:
        ticker = holding.ticker.upper()
        frame = market_data.get(ticker)
        if frame is None or frame.empty:
            continue
        metrics = _compute_metrics(ticker, frame["Close"], holding.quantity, settings.var_confidence)
        risk_metrics[ticker] = metrics

    return {"risk_metrics": risk_metrics}
