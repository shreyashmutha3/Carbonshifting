from typing import List
from .decision_models import ScenarioModel, ImpactModel

class ScenarioEngine:
    def generate_scenarios(self, issue: str) -> List[ScenarioModel]:
        """
        Generates what-if analysis based on the issue.
        """
        scenarios = []
        if "delay" in issue.lower():
            scenarios.append(ScenarioModel(
                scenario="What if Vendor A is replaced?",
                risk="Medium",
                impact=ImpactModel(schedule_delay_days=-5, budget_impact=10000.0),
                recommendation="Switch to Vendor B (Faster, more expensive)"
            ))
            scenarios.append(ScenarioModel(
                scenario="What if inspection is delayed 5 days?",
                risk="High",
                impact=ImpactModel(schedule_delay_days=5, budget_impact=2000.0),
                recommendation="Wait for current vendor, delay downstream tasks."
            ))
        return scenarios
