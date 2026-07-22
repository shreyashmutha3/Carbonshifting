import os
import sys
import json
from unittest.mock import MagicMock

# Add the parent directory to the path so we can import backend
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.agents.spec_agent import SpecComplianceAgent

def main():
    print("=== Testing Spec Compliance Agent ===")
    
    # Check if we have OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        print("WARNING: OPENAI_API_KEY not set. Mocking LLM response...")
        
        # We'll just mock the check_compliance method to show what it would do
        agent = SpecComplianceAgent()
        
        # Override the check_compliance for testing without API key
        def mock_check(submittal_id, master_spec_id="master_spec_001"):
            print(f"Mocking check for submittal: {submittal_id} against master spec: {master_spec_id}")
            return {
                "status": "success",
                "submittal_id": submittal_id,
                "is_compliant": False,
                "deviations": [
                    {
                        "parameter": "Battery Runtime",
                        "required_value": "15 minutes",
                        "submitted_value": "10 minutes",
                        "severity": "high"
                    },
                    {
                        "parameter": "Cooling Capacity",
                        "required_value": "100 kW",
                        "submitted_value": "95 kW",
                        "severity": "medium"
                    }
                ]
            }
            
        agent.check_compliance = mock_check
        result = agent.check_compliance("submittal_001")
    else:
        print("OPENAI_API_KEY found. Running real agent...")
        agent = SpecComplianceAgent()
        result = agent.check_compliance("submittal_001")
        
    print("\nResult:")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
