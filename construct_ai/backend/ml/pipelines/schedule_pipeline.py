from ..datasets import DatasetBuilder
from ..feature_engineering import FeatureEngineering
from ..training_pipeline import TrainingPipeline
from ..model_registry import ModelRegistry
from ..model_loader import ModelLoader
from ..models.schedule_model import ScheduleModel

class SchedulePipeline:
    def __init__(self, registry: ModelRegistry, loader: ModelLoader):
        self.registry = registry
        self.loader = loader
        
    def run(self):
        # 1. Load Data
        df = DatasetBuilder("tasks").build()
        
        # 2. Engineer Features
        df = FeatureEngineering.generate_task_features(df)
        
        # 3. Train
        trainer = TrainingPipeline()
        model_def = ScheduleModel()
        model_obj, score = trainer.train(df, target_col="is_critical", model_type=model_def.get_algorithm())
        
        # 4. Save and Register
        version = "1.0.0"
        self.loader.save("ScheduleDelay", version, model_obj)
        self.registry.register_model("ScheduleDelay", version, model_def.get_algorithm(), {"accuracy": score})
        
        return score
