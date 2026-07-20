from fastapi import APIRouter
from ..decision.decision_engine import DecisionEngine
from ..decision.decision_models import DecisionRequest

router = APIRouter()
engine = DecisionEngine()

@router.post("/analyze")
def analyze_decision(request: DecisionRequest):
    return engine.analyze_and_recommend(request)

@router.post("/recommend")
def recommend_action(request: DecisionRequest):
    return engine.analyze_and_recommend(request).get("recommendations", [])

@router.post("/scenario")
def simulate_scenario(request: DecisionRequest):
    return engine.scenario_engine.generate_scenarios(request.issue_description)

@router.post("/root-cause")
def find_root_cause(request: DecisionRequest):
    return engine.root_cause_engine.identify(request.issue_description, request.project_id)

@router.post("/prioritize")
def prioritize_impact():
    # Stub for direct priority checks
    return {"status": "ok"}

@router.get("/history")
def get_decision_history():
    # Stub for fetching DecisionHistory from Postgres
    return {"history": []}
