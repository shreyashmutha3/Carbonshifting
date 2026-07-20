import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class ModelRegistry:
    """
    Simulates storing model metadata and pointers.
    """
    def __init__(self):
        self._registry = {}

    def register_model(self, name: str, version: str, model_type: str, metrics: Dict[str, float]):
        key = f"{name}_v{version}"
        self._registry[key] = {
            "name": name,
            "version": version,
            "model_type": model_type,
            "metrics": metrics,
            "deployment_stage": "Staging"
        }
        logger.info(f"Registered model {key} with metrics: {metrics}")

    def promote_model(self, name: str, version: str):
        key = f"{name}_v{version}"
        if key in self._registry:
            self._registry[key]["deployment_stage"] = "Production"
            logger.info(f"Promoted {key} to Production")

    def get_model_info(self, name: str, version: str) -> Dict[str, Any]:
        return self._registry.get(f"{name}_v{version}")
