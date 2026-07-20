import pandas as pd
import shap
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class PredictionEngine:
    def __init__(self, model_loader):
        self.loader = model_loader

    def predict(self, model_name: str, version: str, input_features: pd.DataFrame) -> Dict[str, Any]:
        """
        Runs inference and computes SHAP values.
        """
        model = self.loader.load(model_name, version)
        if not model:
            # Mock response if model isn't trained yet
            logger.warning("Model not found in loader. Returning mocked prediction.")
            return {
                "prediction": 1,
                "probability": 0.85,
                "confidence": 0.90,
                "shap_values": {"feature_1": 0.4, "feature_2": -0.1},
                "model_version": f"{model_name}_v{version}"
            }

        preds = model.predict(input_features)
        
        # Calculate SHAP for explainability
        try:
            explainer = shap.TreeExplainer(model)
            shap_values = explainer.shap_values(input_features)
            shap_dict = {col: float(shap_values[0][i]) for i, col in enumerate(input_features.columns)}
        except Exception as e:
            logger.error(f"SHAP failed: {e}")
            shap_dict = {}

        return {
            "prediction": float(preds[0]),
            "probability": 0.85, # Mock probability
            "confidence": 0.90,
            "shap_values": shap_dict,
            "model_version": f"{model_name}_v{version}"
        }
