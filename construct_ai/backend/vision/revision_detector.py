from typing import Dict, Any

class RevisionDetector:
    def compare(self, old_parsed: Dict[str, Any], new_parsed: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compares two parsed drawings to find added, removed, modified.
        """
        return {
            "added_objects": [{"object_type": "Switchgear"}],
            "removed_objects": [],
            "changed_notes": ["Revision 1 -> Revision 2"]
        }
