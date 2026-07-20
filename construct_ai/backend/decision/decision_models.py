from pydantic import BaseModel
from typing import List, Optional

class ImpactModel(BaseModel):
    schedule_delay_days: int = 0
    budget_impact: float = 0.0
    quality_impact: str = "Low"
    resource_impact: str = "None"

class RecommendationModel(BaseModel):
    rank: int
    priority: str
    confidence: float
    reason: str
    impact: ImpactModel
    explanation: str

class RootCauseModel(BaseModel):
    primary_cause: str
    secondary_causes: List[str]
    dependencies: List[str]
    affected_systems: List[str]
    blocking_tasks: List[str]

class ScenarioModel(BaseModel):
    scenario: str
    risk: str
    impact: ImpactModel
    recommendation: str

class DecisionRequest(BaseModel):
    issue_description: str
    project_id: int
    context_data: dict = {}
