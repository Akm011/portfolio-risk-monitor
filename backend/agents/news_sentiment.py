"""News Sentiment Agent — RAG pipeline over financial news headlines."""

from __future__ import annotations

import re
from typing import Any

import httpx

from backend.config import get_settings
from backend.data.mock_data import MOCK_NEWS
from backend.observability.azure_insights import record_action
from backend.schemas.state import AgentState

_POSITIVE = {"growth", "beat", "strong", "wins", "upgrade", "surge", "profit", "record"}
_NEGATIVE = {"headwind", "decline", "loss", "downgrade", "risk", "volatility", "crisis", "weak"}


def _score_text(text: str) -> float:
    tokens = set(re.findall(r"[a-z]+", text.lower()))
    pos = len(tokens & _POSITIVE)
    neg = len(tokens & _NEGATIVE)
    if pos == neg == 0:
        return 0.0
    return float((pos - neg) / max(pos + neg, 1))


def _fetch_news_api(ticker: str) -> list[str]:
    settings = get_settings()
    if not settings.news_api_key:
        return []

    symbol = ticker.split(".")[0]
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": symbol,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 5,
        "apiKey": settings.news_api_key,
    }
    try:
        response = httpx.get(url, params=params, timeout=15.0)
        response.raise_for_status()
        articles = response.json().get("articles", [])
        return [a.get("title", "") for a in articles if a.get("title")]
    except Exception:
        return []


def _get_headlines(ticker: str, use_mock: bool) -> list[str]:
    if use_mock:
        return MOCK_NEWS.get(ticker, MOCK_NEWS.get("TCS.NS", []))

    headlines = _fetch_news_api(ticker)
    if headlines:
        return headlines
    return MOCK_NEWS.get(ticker, ["No recent headlines available for sentiment scoring."])


@record_action("news_sentiment")
def run_news_sentiment(state: AgentState) -> dict[str, Any]:
    portfolio = state["portfolio"]
    use_mock = state.get("use_mock_data", False)
    sentiment_scores: dict[str, float] = {}

    for holding in portfolio:
        ticker = holding.ticker.upper()
        headlines = _get_headlines(ticker, use_mock)
        if not headlines:
            sentiment_scores[ticker] = 0.0
            continue
        scores = [_score_text(headline) for headline in headlines]
        sentiment_scores[ticker] = round(sum(scores) / len(scores), 4)

    return {"sentiment_scores": sentiment_scores}
