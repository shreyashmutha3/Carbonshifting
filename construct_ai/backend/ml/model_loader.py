import logging

logger = logging.getLogger(__name__)

class ModelLoader:
    """
    Handles loading serialized models (Pickle/Joblib).
    Mocked for this implementation.
    """
    def __init__(self):
        self.models = {}

    def load(self, name: str, version: str):
        logger.info(f"Loading model {name} v{version}")
        return self.models.get(f"{name}_v{version}")

    def save(self, name: str, version: str, model_obj):
        logger.info(f"Saving model {name} v{version}")
        self.models[f"{name}_v{version}"] = model_obj
