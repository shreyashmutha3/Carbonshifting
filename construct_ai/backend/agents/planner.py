from typing import List, Dict, Any

class Planner:
    def plan(self, intent: str, query: str) -> List[Dict[str, Any]]:
        """
        Decides which tools to run and in what order based on intent.
        Returns a list of dicts specifying tool names and their kwargs.
        """
        plan = []
        
        # Example hardcoded plans based on intent
        if intent == "Risk Analysis":
            plan.append({"tool": "graph_tool", "kwargs": {"query": query}})
            plan.append({"tool": "schedule_tool", "kwargs": {"query": query}})
            plan.append({"tool": "risk_tool", "kwargs": {"query": query}})
        elif intent == "Procurement":
            plan.append({"tool": "procurement_tool", "kwargs": {"query": query}})
        elif intent == "Document Search":
            plan.append({"tool": "document_tool", "kwargs": {"query": query}})
        elif intent == "Graph Search":
            plan.append({"tool": "graph_tool", "kwargs": {"query": query}})
        elif intent == "Compliance":
            plan.append({"tool": "compliance_tool", "kwargs": {"query": query}})
        elif intent == "Schedule Query":
            plan.append({"tool": "schedule_tool", "kwargs": {"query": query}})
        elif intent == "Report Generation":
            plan.append({"tool": "report_tool", "kwargs": {"query": query}})
        elif intent == "Vision Analysis":
            plan.append({"tool": "vision_tool", "kwargs": {"query": query}})
            
        return plan
