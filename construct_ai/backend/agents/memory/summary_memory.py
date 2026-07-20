import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

class SummaryMemory:
    """
    Decision Memory and Conversation Summary.
    Stores summaries in PostgreSQL (mocked here).
    """
    def __init__(self):
        # In reality, this interacts with SQLAlchemy Session
        pass

    def summarize_and_store(self, project_id: int, recent_history: List[Dict[str, str]]) -> bool:
        # Calls LLM to summarize recent_history, then stores it in DB.
        summary = "Mock summary of recent interactions."
        logger.info(f"Storing summary for project {project_id}: {summary}")
        return True

    def get_summaries(self, project_id: int) -> List[str]:
        # Fetches past summaries from DB
        return ["Past summary 1", "Past summary 2"]
