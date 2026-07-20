from .decision_models import ImpactModel
from typing import List, Dict, Any

class ImpactEngine:
    def calculate(self, issue: str, matched_rules: List[str], data: Dict[str, Any]) -> ImpactModel:
        """
        Calculates impact mathematically based on matched rules.
        """
        delay = 0
        budget = 0.0
        quality = "Low"
        resource = "None"
        
        if "Project Delay Risk" in matched_rules:
            delay += 10
            budget += 5000.0
            
        if "High Procurement Risk" in matched_rules:
            delay += 5
            budget += 2000.0
            resource = "Supply Chain Blocked"
            
        if "Quality Risk" in matched_rules:
            quality = "High"
            delay += 2
            
        return ImpactModel(
            schedule_delay_days=delay,
            budget_impact=budget,
            quality_impact=quality,
            resource_impact=resource
        )
