from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any
from ..vision.vision_pipeline import VisionPipeline

router = APIRouter()
pipeline = VisionPipeline()

class CompareRequest(BaseModel):
    old_drawing_path: str
    new_drawing_path: str

class AnalyzeRequest(BaseModel):
    drawing_path: str

@router.post("/upload")
def upload_drawing():
    return {"status": "Uploaded"}

@router.post("/analyze")
def analyze_drawing(req: AnalyzeRequest):
    return pipeline.process_drawing(req.drawing_path)

@router.post("/compare")
def compare_drawings(req: CompareRequest):
    return pipeline.compare_drawings(req.old_drawing_path, req.new_drawing_path)

@router.post("/inspection")
def analyze_inspection(req: AnalyzeRequest):
    return pipeline.process_inspection(req.drawing_path)

@router.get("/report/{id}")
def get_report(id: int):
    return {"status": "Generated"}
