import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

class ConversationMemory:
    """
    Holds recent context (short-term memory).
    Does NOT store the entire chat, only recent turns.
    """
    def __init__(self, max_turns: int = 5):
        self.history: List[Dict[str, str]] = []
        self.max_turns = max_turns

    def add_message(self, role: str, content: str):
        self.history.append({"role": role, "content": content})
        if len(self.history) > self.max_turns:
            self.history.pop(0)
            
    def get_recent_context(self) -> List[Dict[str, str]]:
        return self.history
