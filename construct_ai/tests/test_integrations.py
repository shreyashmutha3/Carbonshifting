import pytest
from backend.integrations.connectors.primavera_connector import PrimaveraSync
from backend.integrations.connectors.sap_connector import SAPSync
from backend.integrations.event_bus import event_bus
from backend.integrations.webhooks.webhook_handler import WebhookHandler

def test_primavera_sync():
    sync_engine = PrimaveraSync("endpoint", "creds")
    result = sync_engine.run_sync()
    assert result["status"] == "Success"
    assert result["records_imported"] == 1

def test_sap_sync():
    sync_engine = SAPSync("endpoint", "creds")
    result = sync_engine.run_sync()
    assert result["status"] == "Success"
    assert result["records_imported"] == 1

def test_event_bus():
    received = []
    def mock_callback(payload):
        received.append(payload)
        
    event_bus.subscribe("test_event", mock_callback)
    event_bus.publish("test_event", {"key": "value"})
    
    assert len(received) == 1
    assert received[0]["key"] == "value"

def test_webhook_handler():
    handler = WebhookHandler()
    res = handler.handle_incoming("procore", {"rfi": "123"})
    assert res["status"] == "accepted"
    assert res["event_type"] == "procore_rfi_updated"
