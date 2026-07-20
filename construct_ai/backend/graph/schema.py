from typing import List

def initialize_constraints(session):
    """
    Creates Neo4j constraints to ensure uniqueness and fast lookups.
    """
    constraints = [
        "CREATE CONSTRAINT project_id IF NOT EXISTS FOR (p:Project) REQUIRE p.id IS UNIQUE",
        "CREATE CONSTRAINT user_id IF NOT EXISTS FOR (u:User) REQUIRE u.id IS UNIQUE",
        "CREATE CONSTRAINT document_id IF NOT EXISTS FOR (d:Document) REQUIRE d.id IS UNIQUE",
        "CREATE CONSTRAINT equipment_id IF NOT EXISTS FOR (e:Equipment) REQUIRE e.id IS UNIQUE",
        "CREATE CONSTRAINT room_id IF NOT EXISTS FOR (r:Room) REQUIRE r.id IS UNIQUE"
    ]
    
    for query in constraints:
        try:
            session.run(query)
        except Exception as e:
            print(f"Warning: Constraint creation failed: {e}")

def get_schema_summary() -> dict:
    """
    Returns the supported schema structure for ConstructAI Digital Twin
    """
    return {
        "nodes": [
            "Organization", "User", "Project", "Building", "Floor", "Room",
            "Area", "Equipment", "Vendor", "Specification", "Drawing",
            "Document", "Inspection", "Issue", "CommissioningTest",
            "Task", "Schedule", "Alert"
        ],
        "relationships": [
            "HAS_PROJECT", "HAS_BUILDING", "HAS_FLOOR", "HAS_ROOM",
            "HAS_AREA", "HAS_DOCUMENT", "HAS_DRAWING", "HAS_SPECIFICATION",
            "HAS_TASK", "HAS_SCHEDULE", "HAS_INSPECTION", "HAS_ISSUE",
            "HAS_ALERT", "BELONGS_TO", "REFERENCES", "CONNECTED_TO",
            "INSTALLED_BY", "SUPPLIED_BY", "TESTED_BY", "DEPENDS_ON",
            "ASSIGNED_TO"
        ]
    }
