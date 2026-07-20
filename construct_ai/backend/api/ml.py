from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any

from ..ml.model_registry import ModelRegistry
from ..ml.model_loader import ModelLoader
from ..ml.prediction_engine import PredictionEngine
from ..ml.drift_detection import DriftDetection
from ..ml.pipelines.schedule_pipeline import SchedulePipeline

router = APIRouter()
registry = ModelRegistry()
loader = ModelLoader()
prediction_engine = PredictionEngine(loader)
drift_engine = DriftDetection()

class PredictionRequest(BaseModel):
    model_name: str
    version: str
    features: Dict[str, Any]

@router.post("/train")
def trigger_training(pipeline: str):
    if pipeline == "schedule":
        pipe = SchedulePipeline(registry, loader)
        score = pipe.run()
        return {"status": "success", "pipeline": pipeline, "score": score}
    return {"error": "Pipeline not found"}

@router.post("/predict")
def predict(req: PredictionRequest):
    import pandas as pd
    df = pd.DataFrame([req.features])
    return prediction_engine.predict(req.model_name, req.version, df)

@router.get("/models")
def list_models():
    return {"models": registry._registry}

@router.get("/model/{name}/{version}")
def get_model(name: str, version: str):
    return registry.get_model_info(name, version)

@router.get("/metrics")
def get_metrics():
    return {"metrics": "Not implemented"}

@router.get("/drift")
def check_drift():
    # Mock call
    is_drift = drift_engine.detect_drift(None, None)
    return {"drift_detected": is_drift}

@router.post("/evaluate")
def evaluate_model():
    return {"status": "ok"}
