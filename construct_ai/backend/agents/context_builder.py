from typing import List, Dict, Any

class ContextBuilder:
    def build(self, tool_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Merges outputs from various tools. Limits context size to maximum 
        5 graph entities and 5 document chunks to fit context windows efficiently.
        Returns structured JSON.
        """
        merged_context = {
            "graph": [],
            "documents": [],
            "structured_data": []
        }
        
        for res in tool_results:
            data = res.get("data", {})
            if res.get("tool") == "graph_tool":
                # Ensure we only keep top 5
                merged_context["graph"].extend(data.get("entities", [])[:5])
            elif res.get("tool") == "document_tool":
                merged_context["documents"].extend(data.get("chunks", [])[:5])
            else:
                merged_context["structured_data"].append(data)
                
        # Trim overall lists just in case multiple tools appended
        merged_context["graph"] = merged_context["graph"][:5]
        merged_context["documents"] = merged_context["documents"][:5]
        
        return merged_context
