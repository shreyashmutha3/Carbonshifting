from typing import Dict, Any

def check_vendor_delay(issue: str, data: Dict[str, Any]) -> bool:
    return "vendor" in issue.lower() and "delay" in issue.lower()

def check_inspection_failed(issue: str, data: Dict[str, Any]) -> bool:
    return "inspection" in issue.lower() and "fail" in issue.lower()

def check_schedule_variance(issue: str, data: Dict[str, Any]) -> bool:
    variance = data.get("schedule_variance_percent", 0)
    return variance > 10

def check_commissioning_blocker(issue: str, data: Dict[str, Any]) -> bool:
    return data.get("equipment_commissioned") is False

def check_compliance_risk(issue: str, data: Dict[str, Any]) -> bool:
    return data.get("missing_specification") is True

BUSINESS_RULES = {
    "High Procurement Risk": check_vendor_delay,
    "Quality Risk": check_inspection_failed,
    "Project Delay Risk": check_schedule_variance,
    "Commissioning Blocker": check_commissioning_blocker,
    "Compliance Risk": check_compliance_risk,
}
