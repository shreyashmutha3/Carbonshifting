import pandas as pd
from typing import Dict, Any

class DatasetBuilder:
    def __init__(self, entity_type: str):
        self.entity_type = entity_type

    def build(self) -> pd.DataFrame:
        """
        Loads, validates, cleans and returns a base DataFrame for the entity.
        Mocked for Phase 6.
        """
        if self.entity_type == "tasks":
            data = [
                {"task_id": 1, "duration": 10, "status": "delayed", "vendor_id": 101},
                {"task_id": 2, "duration": 5, "status": "completed", "vendor_id": 102}
            ]
        elif self.entity_type == "vendors":
            data = [
                {"vendor_id": 101, "reliability_score": 85, "active_projects": 3},
                {"vendor_id": 102, "reliability_score": 95, "active_projects": 1}
            ]
        else:
            data = [{"id": 1, "value": 0}]
            
        df = pd.DataFrame(data)
        # Validation & Cleaning would happen here
        df.dropna(inplace=True)
        return df
