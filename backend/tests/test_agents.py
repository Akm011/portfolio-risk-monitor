"""Smoke tests for agent modules using mock data."""

from backend.agents.compliance import run_compliance_check
from backend.agents.data_ingestion import run_data_ingestion
from backend.agents.news_sentiment import run_news_sentiment
from backend.agents.report_generation import run_report_generation
from backend.agents.risk_analysis import run_risk_analysis
from backend.schemas.state import PortfolioHolding
from backend.services.session_store import build_initial_state


def _sample_state():
    portfolio = [
        PortfolioHolding(ticker="RELIANCE.NS", quantity=10, sector="Energy"),
        PortfolioHolding(ticker="TCS.NS", quantity=15, sector="IT"),
    ]
    return build_initial_state("test-session", portfolio, use_mock_data=True, lookback_days=120)


def test_data_ingestion_agent():
    state = _sample_state()
    result = run_data_ingestion(state)
    assert "market_data" in result
    assert "RELIANCE.NS" in result["market_data"]


def test_risk_analysis_agent():
    state = _sample_state()
    state.update(run_data_ingestion(state))
    result = run_risk_analysis(state)
    assert "risk_metrics" in result
    assert len(result["risk_metrics"]) == 2


def test_news_sentiment_agent():
    state = _sample_state()
    result = run_news_sentiment(state)
    assert "sentiment_scores" in result
    assert "RELIANCE.NS" in result["sentiment_scores"]


def test_compliance_agent():
    state = _sample_state()
    state.update(run_data_ingestion(state))
    state.update(run_risk_analysis(state))
    result = run_compliance_check(state)
    assert "compliance_flags" in result
    assert "breach_detected" in result


def test_report_generation_agent():
    state = _sample_state()
    state.update(run_data_ingestion(state))
    state.update(run_risk_analysis(state))
    state.update(run_news_sentiment(state))
    state.update(run_compliance_check(state))
    result = run_report_generation(state)
    assert result["final_report"]
    assert "Portfolio Risk" in result["final_report"]
