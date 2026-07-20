import logging
from typing import Dict, Any
from ..event_bus import event_bus

logger = logging.getLogger(__name__)

class WebhookHandler:
    def handle_incoming(self, source_system: str, payload: Dict[str, Any]):
        """
        Parses incoming webhooks and emits internal events via EventBus.
        """
        logger.info(f"Received webhook from {source_system}")
        
        # Example logic
        if source_system == "procore":
            event_type = "procore_rfi_updated"
        elif source_system == "sap":
            event_type = "sap_po_created"
        elif source_system == "autodesk":
            event_type = "drawing_uploaded"
        else:
            event_type = f"{source_system}_event"
            
        # Emit event to decouple webhook reception from processing
        event_bus.publish(event_type, payload)
        
        return {"status": "accepted", "event_type": event_type}
