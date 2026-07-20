from typing import Dict, Any

class ResponseFormatter:
    def format(self, llm_response: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Formats the final response into structured JSON.
        """
        return {
            "answer": llm_response,
            "sources": {
                "graph_entities_used": len(context.get("graph", [])),
                "document_chunks_used": len(context.get("documents", []))
            }
        }
