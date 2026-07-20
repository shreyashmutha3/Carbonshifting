from ..datasets import DatasetBuilder
from ..training_pipeline import TrainingPipeline
from ..model_registry import ModelRegistry
from ..model_loader import ModelLoader
from ..models.procurement_model import ProcurementModel

class ProcurementPipeline:
    def __init__(self, registry: ModelRegistry, loader: ModelLoader):
        self.registry = registry
        self.loader = loader
        
    def run(self):
        df = DatasetBuilder("vendors").build()
        
        trainer = TrainingPipeline()
        model_def = ProcurementModel()
        model_obj, score = trainer.train(df, target_col="vendor_delay_prob", model_type=model_def.get_algorithm())
        
        version = "1.0.0"
        self.loader.save("ProcurementRisk", version, model_obj)
        self.registry.register_model("ProcurementRisk", version, model_def.get_algorithm(), {"accuracy": score})
        
        return score
