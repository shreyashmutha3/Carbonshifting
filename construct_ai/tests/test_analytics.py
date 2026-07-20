import pytest
from backend.analytics.analytics_engine import AnalyticsEngine
from backend.analytics.executive_engine import ExecutiveEngine
from backend.analytics.report_engine import ReportEngine

def test_analytics_engine():
    engine = AnalyticsEngine()
    data = engine.get_dashboard_overview()
    assert "portfolio_health" in data
    assert "kpis" in data
    assert data["portfolio_health"]["total_projects"] == 12

def test_executive_copilot():
    engine = ExecutiveEngine()
    res = engine.ask_copilot("What is the biggest risk?")
    assert "answer" in res
    assert "confidence" in res
    assert res["confidence"] == 0.92

def test_report_engine():
    engine = ReportEngine()
    res = engine.generate_report("monthly")
    assert res["status"] == "Generated"
    assert "monthly" in res["url"]
