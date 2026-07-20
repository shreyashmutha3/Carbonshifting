from typing import Dict, Any
from .rule_engine import RuleEngine
from .root_cause_engine import RootCauseEngine
from .impact_engine import ImpactEngine
from .scenario_engine import ScenarioEngine
from .recommendation_engine import RecommendationEngine
from .confidence_engine import ConfidenceEngine
from .decision_models import DecisionRequest

class DecisionEngine:
    """
    Facade tying the entire decision intelligence workflow together.
    """
    def __init__(self):
        self.rule_engine = RuleEngine()
        self.root_cause_engine = RootCauseEngine()
        self.impact_engine = ImpactEngine()
        self.scenario_engine = ScenarioEngine()
        self.recommendation_engine = RecommendationEngine()
        self.confidence_engine = ConfidenceEngine()

    def analyze_and_recommend(self, request: DecisionRequest) -> Dict[str, Any]:
        # 1. Execute deterministic rules
        matched_rules = self.rule_engine.execute(request.issue_description, request.context_data)
        
        # 2. Identify Root Cause (via Graph)
        root_cause = self.root_cause_engine.identify(request.issue_description, request.project_id)
        
        # 3. Calculate Impact
        impact = self.impact_engine.calculate(request.issue_description, matched_rules, request.context_data)
        
        # 4. Generate Scenarios
        scenarios = self.scenario_engine.generate_scenarios(request.issue_description)
        
        # 5. Calculate Confidence based on verifiable facts (Mocking graph/doc counts)
        confidence = self.confidence_engine.calculate(matched_rules, graph_nodes_found=2, docs_found=1)
        
        # 5.5 Integrate ML Predictions
        # In reality, this would call backend.ml.prediction_engine
        ml_prediction = {
            "prediction": 1,
            "probability": 0.88,
            "model_version": "ScheduleDelay_v1.0.0",
            "shap_values": {"duration": 0.4, "vendor_delay": 0.2}
        }
        
        # 6. Generate Recommendations
        recommendations = self.recommendation_engine.generate(request.issue_description, matched_rules, confidence)
        
        return {
            "issue": request.issue_description,
            "matched_rules": matched_rules,
            "root_cause": root_cause.model_dump(),
            "overall_impact": impact.model_dump(),
            "ml_prediction": ml_prediction,
            "scenarios": [s.model_dump() for s in scenarios],
            "recommendations": [r.model_dump() for r in recommendations],
            "confidence_score": confidence
        }
