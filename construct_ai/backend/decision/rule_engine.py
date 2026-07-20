import logging
from typing import List, Dict, Any
from .business_rules import BUSINESS_RULES

logger = logging.getLogger(__name__)

class RuleEngine:
    def execute(self, issue: str, data: Dict[str, Any]) -> List[str]:
        """
        Executes business rules deterministically.
        Returns a list of matched risks/rules.
        """
        matched_rules = []
        for rule_name, rule_func in BUSINESS_RULES.items():
            try:
                if rule_func(issue, data):
                    matched_rules.append(rule_name)
                    logger.info(f"Rule matched: {rule_name}")
            except Exception as e:
                logger.error(f"Rule execution failed for {rule_name}: {e}")
                
        return matched_rules
