from ..datasets import DatasetBuilder
from ..training_pipeline import TrainingPipeline
from ..model_registry import ModelRegistry
from ..model_loader import ModelLoader
from ..models.cost_model import CostModel

class CostPipeline:
    def __init__(self, registry: ModelRegistry, loader: ModelLoader):
        self.registry = registry
        self.loader = loader
        
    def run(self):
        df = DatasetBuilder("projects").build()
        
        trainer = TrainingPipeline()
        model_def = CostModel()
        model_obj, score = trainer.train(df, target_col="budget_variance", model_type=model_def.get_algorithm())
        
        version = "1.0.0"
        self.loader.save("CostOverrun", version, model_obj)
        self.registry.register_model("CostOverrun", version, model_def.get_algorithm(), {"mae": score})
        
        return score
