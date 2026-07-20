from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any
from ..integrations.connectors.primavera_connector import PrimaveraSync
from ..integrations.connectors.sap_connector import SAPSync
from ..integrations.connectors.procore_connector import ProcoreSync
from ..integrations.webhooks.webhook_handler import WebhookHandler

router = APIRouter()
webhook_handler = WebhookHandler()

class ConnectionRequest(BaseModel):
    system: str
    endpoint: str
    credentials: str

class SyncRequest(BaseModel):
    system: str
    sync_type: str = "Incremental"

@router.get("/")
def list_integrations():
    return {"status": "ok", "integrations": ["Primavera", "SAP", "Procore", "Autodesk"]}

@router.post("/connect")
def connect_system(req: ConnectionRequest):
    return {"status": "Connected", "system": req.system}

@router.post("/sync")
def sync_data(req: SyncRequest):
    if req.system == "Primavera":
        sync_engine = PrimaveraSync("mock_endpoint", "mock_creds")
    elif req.system == "SAP":
        sync_engine = SAPSync("mock_endpoint", "mock_creds")
    elif req.system == "Procore":
        sync_engine = ProcoreSync("mock_endpoint", "mock_creds")
    else:
        return {"error": "Unknown system"}

    result = sync_engine.run_sync(req.sync_type)
    return result

@router.get("/status")
def get_status():
    return {"Primavera": "Healthy", "SAP": "Healthy"}

@router.post("/test")
def test_connection(req: ConnectionRequest):
    return {"status": "Success", "connected": True}

# Webhook endpoints inside integrations router for simplicity
@router.post("/webhooks/{system}")
def handle_webhook(system: str, payload: Dict[str, Any]):
    return webhook_handler.handle_incoming(system, payload)
