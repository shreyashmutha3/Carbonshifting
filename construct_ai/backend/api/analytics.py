from fastapi import APIRouter
from pydantic import BaseModel
from ..analytics.analytics_engine import AnalyticsEngine
from ..analytics.executive_engine import ExecutiveEngine
from ..analytics.report_engine import ReportEngine
from ..analytics.heatmap_engine import HeatmapEngine
from ..analytics.timeline_engine import TimelineEngine

router = APIRouter()
analytics_engine = AnalyticsEngine()
executive_engine = ExecutiveEngine()
report_engine = ReportEngine()
heatmap_engine = HeatmapEngine()
timeline_engine = TimelineEngine()

class QuestionRequest(BaseModel):
    question: str

class ReportRequest(BaseModel):
    report_type: str

@router.get("/dashboard")
def get_dashboard():
    return analytics_engine.get_dashboard_overview()

@router.get("/portfolio")
def get_portfolio():
    return analytics_engine.portfolio_engine.get_health()

@router.get("/kpis")
def get_kpis():
    return analytics_engine.kpi_engine.get_all_kpis()

@router.get("/heatmaps")
def get_heatmaps():
    return heatmap_engine.get_heatmaps()

@router.get("/timeline")
def get_timeline():
    return timeline_engine.get_timeline()

@router.post("/report")
def generate_report(req: ReportRequest):
    return report_engine.generate_report(req.report_type)

@router.post("/copilot")
def ask_copilot(req: QuestionRequest):
    return executive_engine.ask_copilot(req.question)
