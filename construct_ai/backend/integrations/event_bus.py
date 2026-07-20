import logging
from typing import Callable, List, Dict

logger = logging.getLogger(__name__)

class EventBus:
    """
    Internal Event Bus for decoupled orchestration.
    """
    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = {}

    def subscribe(self, event_type: str, callback: Callable):
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)
        logger.info(f"Subscribed to {event_type}")

    def publish(self, event_type: str, payload: dict):
        logger.info(f"Publishing event {event_type} with payload: {payload}")
        if event_type in self._subscribers:
            for callback in self._subscribers[event_type]:
                try:
                    callback(payload)
                except Exception as e:
                    logger.error(f"Error executing callback for {event_type}: {e}")

# Global Event Bus instance
event_bus = EventBus()
