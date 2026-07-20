import logging
from typing import Dict, Any, List
from .base_tool import BaseTool

logger = logging.getLogger(__name__)

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool: BaseTool):
        if tool.name() in self._tools:
            logger.warning(f"Tool {tool.name()} is already registered. Overwriting.")
        self._tools[tool.name()] = tool
        logger.info(f"Registered tool: {tool.name()}")

    def get_tool(self, name: str) -> BaseTool:
        return self._tools.get(name)

    def list_tools(self) -> List[Dict[str, str]]:
        return [{"name": t.name(), "description": t.description()} for t in self._tools.values()]
