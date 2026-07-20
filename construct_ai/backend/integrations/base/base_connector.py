import abc
import logging

logger = logging.getLogger(__name__)

class BaseConnector(abc.ABC):
    def __init__(self, endpoint: str, credentials: str):
        self.endpoint = endpoint
        self.credentials = credentials

    @abc.abstractmethod
    def authenticate(self):
        pass

    @abc.abstractmethod
    def test_connection(self) -> bool:
        pass

    @abc.abstractmethod
    def pull_data(self, endpoint: str, params: dict = None):
        pass

    @abc.abstractmethod
    def push_data(self, endpoint: str, data: dict):
        pass
