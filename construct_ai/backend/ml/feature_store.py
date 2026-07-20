import pandas as pd
from typing import Dict
import logging

logger = logging.getLogger(__name__)

class FeatureStore:
    """
    Centralized store for precomputed features to ensure models use the same data.
    """
    def __init__(self):
        self._store: Dict[str, pd.DataFrame] = {}

    def save_features(self, entity_name: str, version: str, df: pd.DataFrame):
        key = f"{entity_name}_v{version}"
        self._store[key] = df.copy()
        logger.info(f"Saved features for {key} with shape {df.shape}")

    def get_features(self, entity_name: str, version: str) -> pd.DataFrame:
        key = f"{entity_name}_v{version}"
        if key not in self._store:
            raise ValueError(f"Features {key} not found in store.")
        return self._store[key].copy()
