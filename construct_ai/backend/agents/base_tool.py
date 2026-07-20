from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseTool(ABC):
    @abstractmethod
    def name(self) -> str:
        """Returns the unique name of the tool"""
        pass

    @abstractmethod
    def description(self) -> str:
        """Returns the description of what the tool does"""
        pass

    @abstractmethod
    def validate_input(self, kwargs: Dict[str, Any]) -> bool:
        """Validates if the provided arguments are correct for the tool"""
        pass

    @abstractmethod
    def run(self, **kwargs) -> Dict[str, Any]:
        """Executes the tool logic and returns structured JSON"""
        pass
