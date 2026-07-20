import pytest
import pandas as pd
from backend.ml.datasets import DatasetBuilder
from backend.ml.feature_engineering import FeatureEngineering
from backend.ml.model_registry import ModelRegistry
from backend.ml.model_loader import ModelLoader
from backend.ml.pipelines.schedule_pipeline import SchedulePipeline

def test_dataset_builder():
    builder = DatasetBuilder("tasks")
    df = builder.build()
    assert not df.empty
    assert "duration" in df.columns

def test_feature_engineering():
    df = pd.DataFrame([{"duration": 10}])
    df = FeatureEngineering.generate_task_features(df)
    assert "expected_duration" in df.columns
    assert "schedule_variance" in df.columns
    assert "is_critical" in df.columns

def test_model_registry():
    registry = ModelRegistry()
    registry.register_model("ScheduleDelay", "1.0.0", "xgboost", {"accuracy": 0.95})
    info = registry.get_model_info("ScheduleDelay", "1.0.0")
    assert info["deployment_stage"] == "Staging"
    
    registry.promote_model("ScheduleDelay", "1.0.0")
    info = registry.get_model_info("ScheduleDelay", "1.0.0")
    assert info["deployment_stage"] == "Production"

def test_schedule_pipeline():
    registry = ModelRegistry()
    loader = ModelLoader()
    pipe = SchedulePipeline(registry, loader)
    score = pipe.run()
    
    # Should run successfully and register model
    info = registry.get_model_info("ScheduleDelay", "1.0.0")
    assert info is not None
    assert score is not None
