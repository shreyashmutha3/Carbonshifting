import logging
from typing import Dict, Any
from .intent_classifier import IntentClassifier
from .planner import Planner
from .tool_registry import ToolRegistry
from .context_builder import ContextBuilder
from .llm_provider import LLMProvider
from .response_formatter import ResponseFormatter

logger = logging.getLogger(__name__)

class Orchestrator:
    """
    The main AI Brain orchestrating the flow:
    Intent -> Planner -> Tools -> Context -> LLM -> Response
    """
    def __init__(self, tool_registry: ToolRegistry):
        self.classifier = IntentClassifier()
        self.planner = Planner()
        self.registry = tool_registry
        self.context_builder = ContextBuilder()
        self.llm = LLMProvider()
        self.formatter = ResponseFormatter()

    def handle_query(self, query: str) -> Dict[str, Any]:
        logger.info(f"Received query: {query}")
        
        # 1. Intent Detection
        intent = self.classifier.classify(query)
        logger.info(f"Detected intent: {intent}")
        
        # 2. Planning
        plan = self.planner.plan(intent, query)
        logger.info(f"Execution plan: {plan}")
        
        # 3. Tool Execution
        results = []
        for step in plan:
            tool_name = step.get("tool")
            kwargs = step.get("kwargs", {})
            tool = self.registry.get_tool(tool_name)
            if tool:
                if tool.validate_input(kwargs):
                    logger.info(f"Executing tool: {tool_name}")
                    try:
                        res = tool.run(**kwargs)
                        results.append(res)
                    except Exception as e:
                        logger.error(f"Tool {tool_name} failed: {e}")
                else:
                    logger.warning(f"Invalid input for {tool_name}")
            else:
                logger.error(f"Tool {tool_name} not found in registry")
                
        # 4. Context Merge
        context = self.context_builder.build(results)
        
        # 5. LLM Generation
        llm_response = self.llm.generate(query, context)
        
        # 6. Structured Formatting
        final_response = self.formatter.format(llm_response, context)
        final_response["intent"] = intent
        
        return final_response
