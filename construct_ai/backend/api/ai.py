from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict, Any
from ..agents.orchestrator import Orchestrator
from ..agents.tool_registry import ToolRegistry
from ..agents.tools.document_tool import DocumentTool
from ..agents.tools.graph_tool import GraphTool
from ..agents.tools.schedule_tool import ScheduleTool
from ..agents.tools.risk_tool import RiskTool
from ..agents.tools.compliance_tool import ComplianceTool
from ..agents.tools.procurement_tool import ProcurementTool
from ..agents.tools.report_tool import ReportTool
from ..agents.tools.vision_tool import VisionTool

router = APIRouter()

# Initialize global orchestrator
registry = ToolRegistry()
registry.register(DocumentTool())
registry.register(GraphTool())
registry.register(ScheduleTool())
registry.register(RiskTool())
registry.register(ComplianceTool())
registry.register(ProcurementTool())
registry.register(ReportTool())
registry.register(VisionTool())

orchestrator = Orchestrator(registry)

class ChatRequest(BaseModel):
    query: str
    project_id: int

@router.post("/chat")
def ai_chat(req: ChatRequest):
    result = orchestrator.handle_query(req.query)
    return result

@router.post("/plan")
def get_execution_plan(req: ChatRequest):
    intent = orchestrator.classifier.classify(req.query)
    plan = orchestrator.planner.plan(intent, req.query)
    return {"intent": intent, "plan": plan}

@router.get("/tools")
def get_registered_tools():
    return {"tools": registry.list_tools()}

@router.post("/summarize")
def summarize_conversation(project_id: int):
    return {"status": "Summarized", "project_id": project_id}

@router.get("/health")
def ai_health():
    return {"status": "ok", "components": ["intent_classifier", "planner", "tool_registry", "llm_provider"]}
