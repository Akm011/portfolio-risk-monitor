"""Data Ingestion Agent — portfolio holdings and live/historical prices."""

from __future__ import annotations

from typing import Any

import httpx
import pandas as pd
import yfinance as yf

from backend.config import get_settings
from backend.data.mock_data import get_mock_ohlcv
from backend.observability.azure_insights import record_action
from backend.schemas.state import AgentState, PortfolioHolding


def _fetch_alpha_vantage(ticker: str, lookback_days: int) -> pd.DataFrame | None:
    settings = get_settings()
    if not settings.alpha_vantage_api_key:
        return None

    symbol = ticker.replace(".NS", "").replace(".BO", "")
    url = "https://www.alphavantage.co/query"
    params = {
        "function": "TIME_SERIES_DAILY_ADJUSTED",
        "symbol": symbol,
        "outputsize": "full" if lookback_days > 100 else "compact",
        "apikey": settings.alpha_vantage_api_key,
    }

    try:
        response = httpx.get(url, params=params, timeout=20.0)
        response.raise_for_status()
        payload = response.json()
        series = payload.get("Time Series (Daily)", {})
        if not series:
            return None
        rows = []
        for date_str, values in series.items():
            rows.append(
                {
                    "Date": pd.Timestamp(date_str),
                    "Open": float(values["1. open"]),
                    "High": float(values["2. high"]),
                    "Low": float(values["3. low"]),
                    "Close": float(values["4. close"]),
                    "Volume": float(values["6. volume"]),
                }
            )
        frame = pd.DataFrame(rows).set_index("Date").sort_index()
        return frame.tail(lookback_days)
    except Exception:
        return None


def _fetch_yfinance(ticker: str, lookback_days: int) -> pd.DataFrame:
    history = yf.download(
        ticker,
        period=f"{lookback_days}d",
        interval="1d",
        progress=False,
        auto_adjust=True,
    )
    if history.empty:
        raise ValueError(f"No market data returned for {ticker}")
    if isinstance(history.columns, pd.MultiIndex):
        history.columns = history.columns.get_level_values(0)
    return history[["Open", "High", "Low", "Close", "Volume"]].dropna()


@record_action("data_ingestion")
def run_data_ingestion(state: AgentState) -> dict[str, Any]:
    portfolio: list[PortfolioHolding] = state["portfolio"]
    lookback_days = state.get("lookback_days", 252)
    use_mock = state.get("use_mock_data", False)

    market_data: dict[str, pd.DataFrame] = {}

    for holding in portfolio:
        ticker = holding.ticker.upper()
        if use_mock:
            market_data[ticker] = get_mock_ohlcv(ticker, lookback_days)
            continue

        frame = _fetch_alpha_vantage(ticker, lookback_days)
        if frame is None or frame.empty:
            frame = _fetch_yfinance(ticker, lookback_days)
        market_data[ticker] = frame

    return {"market_data": market_data}
