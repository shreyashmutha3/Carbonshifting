import pytest
from backend.decision.rule_engine import RuleEngine
from backend.decision.priority_engine import PriorityEngine
from backend.decision.decision_models import ImpactModel
from backend.decision.decision_engine import DecisionEngine, DecisionRequest

def test_rule_engine():
    engine = RuleEngine()
    matched = engine.execute("vendor delay on transformer", {})
    assert "High Procurement Risk" in matched

def test_priority_engine():
    engine = PriorityEngine()
    
    impact_critical = ImpactModel(schedule_delay_days=15, budget_impact=15000.0)
    assert engine.assign(impact_critical) == "Critical"
    
    impact_high = ImpactModel(schedule_delay_days=6, budget_impact=0.0)
    assert engine.assign(impact_high) == "High"
    
    impact_low = ImpactModel(schedule_delay_days=0, budget_impact=0.0)
    assert engine.assign(impact_low) == "Low"

def test_decision_engine():
    engine = DecisionEngine()
    req = DecisionRequest(issue_description="vendor delay", project_id=1)
    
    res = engine.analyze_and_recommend(req)
    assert "High Procurement Risk" in res["matched_rules"]
    assert res["root_cause"]["primary_cause"] == "Late Transformer Delivery"
    assert len(res["recommendations"]) > 0
    assert res["recommendations"][0]["priority"] in ["Critical", "High", "Medium", "Low"]
