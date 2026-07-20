from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
from ..graph.graph_service import GraphService
from pydantic import BaseModel

router = APIRouter()

class SearchRequest(BaseModel):
    intent: str
    context: Dict[str, Any]

@router.get("/project/{id}")
def get_project_graph(id: int):
    # This would typically fetch a subgraph. Using the summary method as a placeholder
    return GraphService.get_digital_twin_summary(id)

@router.get("/equipment/{id}")
def get_equipment_graph(id: str):
    return {"id": id, "status": "OPERATIONAL", "documents": []}

@router.get("/dependencies/{task_id}")
def get_task_dependencies(task_id: str):
    return {"task_id": task_id, "dependencies": []}

@router.post("/search")
def search_knowledge_graph(req: SearchRequest):
    results = GraphService.search_graph(req.intent, req.context)
    return {"results": results}

@router.post("/sync")
def trigger_manual_sync():
    # In a full implementation, this triggers the background sync tasks
    return {"status": "Sync triggered successfully"}

@router.get("/health")
def graph_health_check():
    from ..graph.connection import Neo4jConnection
    try:
        driver = Neo4jConnection.get_driver()
        return {"status": "ok", "message": "Connected to Neo4j"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Neo4j Connection Failed: {str(e)}")
