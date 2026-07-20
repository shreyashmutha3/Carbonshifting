import abc
import logging
from typing import List, Dict, Any
from .base_connector import BaseConnector
from .base_adapter import BaseAdapter

logger = logging.getLogger(__name__)

class BaseSync(abc.ABC):
    def __init__(self, connector: BaseConnector, adapter: BaseAdapter):
        self.connector = connector
        self.adapter = adapter

    def run_sync(self, sync_type: str = "Incremental") -> Dict[str, Any]:
        logger.info(f"Starting {sync_type} sync...")
        try:
            self.connector.authenticate()
            raw_data = self.connector.pull_data("/data")
            
            normalized_records = [self.adapter.normalize(record) for record in raw_data]
            
            # Logic to save normalized_records to ConstructAI DB / Knowledge Graph goes here
            logger.info(f"Successfully synced {len(normalized_records)} records.")
            return {"status": "Success", "records_imported": len(normalized_records), "errors": 0}
        except Exception as e:
            logger.error(f"Sync failed: {e}")
            return {"status": "Failed", "records_imported": 0, "errors": 1, "error_msg": str(e)}
