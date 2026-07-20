from ..base.base_connector import BaseConnector
from ..base.base_adapter import BaseAdapter
from ..base.base_sync import BaseSync
from typing import Dict, Any

class SAPConnector(BaseConnector):
    def authenticate(self):
        return True

    def test_connection(self) -> bool:
        return True

    def pull_data(self, endpoint: str, params: dict = None):
        # Mock pulling ERP data (e.g. Purchase Orders)
        return [{"po_number": "PO-99921", "vendor": "SteelCo", "amount": 50000}]

    def push_data(self, endpoint: str, data: dict):
        return True

class SAPAdapter(BaseAdapter):
    def normalize(self, external_data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "entity_type": "Procurement",
            "po_id": external_data.get("po_number"),
            "vendor_name": external_data.get("vendor"),
            "cost": external_data.get("amount")
        }

    def denormalize(self, internal_data: Dict[str, Any]) -> Dict[str, Any]:
        return {"po_number": internal_data.get("po_id")}

class SAPSync(BaseSync):
    def __init__(self, endpoint: str, credentials: str):
        super().__init__(SAPConnector(endpoint, credentials), SAPAdapter())
