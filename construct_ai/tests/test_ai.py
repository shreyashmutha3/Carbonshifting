import pytest
from backend.agents.intent_classifier import IntentClassifier
from backend.agents.planner import Planner
from backend.agents.tool_registry import ToolRegistry
from backend.agents.tools.document_tool import DocumentTool
from backend.agents.context_builder import ContextBuilder
from backend.agents.orchestrator import Orchestrator

def test_intent_classifier():
    classifier = IntentClassifier()
    assert classifier.classify("Find the transformer spec document") == "Document Search"
    assert classifier.classify("Is the critical path delayed?") == "Schedule Query"
    assert classifier.classify("Are there any blocked vendors?") == "Risk Analysis"
    assert classifier.classify("What is ConstructAI?") == "General Chat"

def test_planner():
    planner = Planner()
    plan = planner.plan("Risk Analysis", "query")
    assert len(plan) == 3
    assert plan[0]["tool"] == "graph_tool"
    assert plan[1]["tool"] == "schedule_tool"
    assert plan[2]["tool"] == "risk_tool"

def test_tool_registry():
    registry = ToolRegistry()
    registry.register(DocumentTool())
    
    tool = registry.get_tool("document_tool")
    assert tool is not None
    assert tool.name() == "document_tool"
    
def test_context_builder():
    builder = ContextBuilder()
    mock_results = [
        {"tool": "graph_tool", "data": {"entities": [{"id": 1}, {"id": 2}]}},
        {"tool": "document_tool", "data": {"chunks": [{"content": "a"}, {"content": "b"}]}},
        {"tool": "schedule_tool", "data": {"critical_path_delayed": True}}
    ]
    
    context = builder.build(mock_results)
    assert len(context["graph"]) == 2
    assert len(context["documents"]) == 2
    assert len(context["structured_data"]) == 1
    assert context["structured_data"][0]["critical_path_delayed"] is True

def test_orchestrator():
    registry = ToolRegistry()
    registry.register(DocumentTool())
    orchestrator = Orchestrator(registry)
    
    response = orchestrator.handle_query("Find document about transformer")
    assert response["intent"] == "Document Search"
    assert "answer" in response
    assert response["sources"]["document_chunks_used"] > 0
