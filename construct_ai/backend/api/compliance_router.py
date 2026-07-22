from fastapi import APIRouter, HTTPException, BackgroundTasks, UploadFile, File
import os
from pydantic import BaseModel
from typing import Optional
from ..rag.document_pipeline import ingest_document
from ..agents.spec_agent import SpecComplianceAgent

router = APIRouter()
spec_agent = SpecComplianceAgent()

class CheckComplianceResponse(BaseModel):
    status: str
    message: Optional[str] = None
    deviations: list
    is_compliant: bool
    submittal_id: str

@router.post("/ingest")
async def ingest_file(
    background_tasks: BackgroundTasks, 
    file: UploadFile = File(...), 
    doc_id: str = "submittal_001",
    doc_type: str = "submittal"
):
    """
    Ingest a PDF document into the RAG pipeline.
    doc_type should be 'master_spec' or 'submittal'
    """
    # Save the file temporarily
    file_path = f"/tmp/{file.filename}"
    
    # In a real app we'd save async, here we do a simple sync write
    with open(file_path, "wb") as f:
        f.write(await file.read())
        
    def process_and_clean():
        success = ingest_document(file_path, doc_id, doc_type)
        if os.path.exists(file_path):
            os.remove(file_path)
            
    background_tasks.add_task(process_and_clean)
    return {"status": "processing", "doc_id": doc_id, "doc_type": doc_type}

@router.get("/check/{submittal_id}")
async def check_compliance(submittal_id: str):
    """
    Run the Spec Compliance Agent against a submittal.
    """
    result = spec_agent.check_compliance(submittal_id)
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])
        
    return result
