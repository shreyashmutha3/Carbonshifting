from typing import List

class ConfidenceEngine:
    def calculate(self, matched_rules: List[str], graph_nodes_found: int, docs_found: int) -> float:
        """
        Calculates confidence score based on facts, not LLM hallucination.
        """
        score = 50.0 # Base
        
        if matched_rules:
            score += 20.0
        if graph_nodes_found > 0:
            score += 15.0
        if docs_found > 0:
            score += 15.0
            
        return min(score, 100.0)
