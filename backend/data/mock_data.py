"""Mock market data for parallel development without live API keys."""

from __future__ import annotations

import numpy as np
import pandas as pd


def get_mock_ohlcv(ticker: str, lookback_days: int = 252) -> pd.DataFrame:
    rng = np.random.default_rng(abs(hash(ticker)) % (2**32))
    dates = pd.bdate_range(end=pd.Timestamp.today(), periods=lookback_days)
    base = 100 + (abs(hash(ticker)) % 500)
    returns = rng.normal(0.0004, 0.018, size=len(dates))
    prices = base * np.cumprod(1 + returns)
    return pd.DataFrame(
        {
            "Open": prices * 0.995,
            "High": prices * 1.01,
            "Low": prices * 0.99,
            "Close": prices,
            "Volume": rng.integers(100_000, 2_000_000, size=len(dates)),
        },
        index=dates,
    )


MOCK_NEWS: dict[str, list[str]] = {
    "RELIANCE.NS": [
        "Reliance Industries reports steady refining margins amid global volatility.",
        "Analysts maintain neutral outlook on Reliance energy segment.",
    ],
    "TCS.NS": [
        "TCS wins multi-year digital transformation deal in Europe.",
        "IT sector faces headwinds from delayed enterprise spending.",
    ],
    "HDFCBANK.NS": [
        "HDFC Bank deposit growth remains strong in Q1.",
        "RBI maintains cautious stance on unsecured lending growth.",
    ],
}
