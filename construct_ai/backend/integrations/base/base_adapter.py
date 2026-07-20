import abc
from typing import Dict, Any

class BaseAdapter(abc.ABC):
    @abc.abstractmethod
    def normalize(self, external_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Converts external data format into ConstructAI internal domain model.
        """
        pass

    @abc.abstractmethod
    def denormalize(self, internal_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Converts ConstructAI internal domain model into external data format.
        """
        pass
