class IntentClassifier:
    def classify(self, query: str) -> str:
        """
        Lightweight Python rules first intent classification.
        Returns one of: Document Search, Graph Search, Schedule Query, 
        Risk Analysis, Compliance, Procurement, Report Generation, Vision Analysis, General Chat.
        """
        q = query.lower()
        if any(word in q for word in ["document", "pdf", "spec"]):
            return "Document Search"
        elif any(word in q for word in ["schedule", "delay", "critical path", "time"]):
            return "Schedule Query"
        elif any(word in q for word in ["risk", "blocked", "failed", "danger"]):
            return "Risk Analysis"
        elif any(word in q for word in ["compliance", "valid", "missing", "inspection"]):
            return "Compliance"
        elif any(word in q for word in ["vendor", "material", "purchase", "delivery"]):
            return "Procurement"
        elif any(word in q for word in ["report", "summary", "executive"]):
            return "Report Generation"
        elif any(word in q for word in ["image", "photo", "vision", "picture"]):
            return "Vision Analysis"
        elif any(word in q for word in ["room", "equipment", "project", "building"]):
            return "Graph Search"
        else:
            return "General Chat"
