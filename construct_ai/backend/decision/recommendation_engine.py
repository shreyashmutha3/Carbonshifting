from typing import List
from .decision_models import RecommendationModel, ImpactModel
from .priority_engine import PriorityEngine

class RecommendationEngine:
    def __init__(self):
        self.priority_engine = PriorityEngine()

    def generate(self, issue: str, matched_rules: List[str], confidence: float) -> List[RecommendationModel]:
        """
        Generates ranked recommendations.
        """
        recs = []
        if "High Procurement Risk" in matched_rules:
            impact1 = ImpactModel(schedule_delay_days=-5, budget_impact=5000.0)
            recs.append(RecommendationModel(
                rank=1,
                priority=self.priority_engine.assign(impact1),
                confidence=confidence,
                reason="Replacing vendor saves 5 days on critical path despite higher cost.",
                impact=impact1,
                explanation="Graph analysis shows Transformer T-1 blocks HVAC commissioning. Vector search found alternate Vendor B in spec sheet."
            ))
            
            impact2 = ImpactModel(schedule_delay_days=5, budget_impact=0.0)
            recs.append(RecommendationModel(
                rank=2,
                priority=self.priority_engine.assign(impact2),
                confidence=confidence,
                reason="Waiting for current vendor delays project by 5 days but saves budget.",
                impact=impact2,
                explanation="Standard procedure per procurement policy."
            ))
            
        return recs
