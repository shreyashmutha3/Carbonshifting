from .decision_models import ImpactModel

class PriorityEngine:
    def assign(self, impact: ImpactModel) -> str:
        """
        Assigns priority Critical, High, Medium, Low
        """
        if impact.schedule_delay_days > 14 or impact.budget_impact > 10000:
            return "Critical"
        elif impact.schedule_delay_days > 5 or impact.quality_impact == "High":
            return "High"
        elif impact.schedule_delay_days > 0:
            return "Medium"
        return "Low"
