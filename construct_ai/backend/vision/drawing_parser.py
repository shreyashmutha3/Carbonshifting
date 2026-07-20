from typing import Dict, Any

class DrawingParser:
    def parse(self, objects: list, annotations: list) -> Dict[str, Any]:
        """
        Takes raw objects and annotations and builds a structured JSON representation.
        """
        return {
            "equipment": [obj for obj in objects if obj["object_type"] in ["Transformer", "Valve"]],
            "annotations": annotations
        }
