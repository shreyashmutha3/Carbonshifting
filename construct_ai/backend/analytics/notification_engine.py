import logging

logger = logging.getLogger(__name__)

class NotificationEngine:
    def send_notification(self, recipient: str, channel: str, message: str):
        logger.info(f"Sending notification to {recipient} via {channel}: {message}")
        return True
