import os
import json

def seed_demo_data():
    print("Seeding ConstructAI Demo Data...")
    
    demo_project = {
        "id": 1,
        "name": "Project Alpha - Data Center",
        "budget": 150000000,
        "status": "In Progress"
    }
    
    demo_rfis = [
        {"id": "RFI-001", "title": "Foundation Spec Clarification", "status": "Open", "priority": "High"},
        {"id": "RFI-002", "title": "HVAC Duct Routing", "status": "Closed", "priority": "Medium"}
    ]
    
    demo_vendors = [
        {"id": "V-01", "name": "SteelCo", "reliability_score": 0.95},
        {"id": "V-02", "name": "Global Electric", "reliability_score": 0.88}
    ]
    
    # In a real scenario, this would populate PostgreSQL and Neo4j
    print(f"Created demo project: {demo_project['name']}")
    print(f"Created {len(demo_rfis)} sample RFIs")
    print(f"Created {len(demo_vendors)} sample Vendors")
    print("Demo Data Seeding Complete!")

if __name__ == "__main__":
    seed_demo_data()
