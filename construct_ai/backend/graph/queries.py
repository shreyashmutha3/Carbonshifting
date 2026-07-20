from typing import Dict, Any

def create_project_query(project_id: int, name: str, status: str) -> str:
    return f"""
    MERGE (p:Project {{id: {project_id}}})
    SET p.name = '{name}', p.status = '{status}', p.last_updated = timestamp()
    RETURN p
    """

def link_document_to_project_query(doc_id: int, project_id: int, filename: str) -> str:
    return f"""
    MATCH (p:Project {{id: {project_id}}})
    MERGE (d:Document {{id: {doc_id}}})
    SET d.filename = '{filename}', d.last_updated = timestamp()
    MERGE (p)-[:HAS_DOCUMENT]->(d)
    RETURN d, p
    """

def create_equipment_query(equip_id: str, name: str, status: str, room_id: str = None) -> str:
    q = f"""
    MERGE (e:Equipment {{id: '{equip_id}'}})
    SET e.name = '{name}', e.status = '{status}', e.last_updated = timestamp()
    """
    if room_id:
        q += f"""
        WITH e
        MATCH (r:Room {{id: '{room_id}'}})
        MERGE (r)-[:HAS_EQUIPMENT]->(e)
        """
    q += " RETURN e"
    return q

def search_graph_by_intent(intent: str, context: Dict[str, Any]) -> str:
    # A generic query dispatcher based on intent
    if intent == "find_equipment":
        project_id = context.get("project_id")
        return f"""
        MATCH (p:Project {{id: {project_id}}})-[:HAS_BUILDING]->()-[:HAS_FLOOR]->()-[:HAS_ROOM]->()-[:HAS_EQUIPMENT]->(e:Equipment)
        RETURN e.id AS id, e.name AS name, e.status AS status LIMIT 50
        """
    elif intent == "find_delayed_tasks":
        project_id = context.get("project_id")
        return f"""
        MATCH (p:Project {{id: {project_id}}})-[:HAS_SCHEDULE]->()-[:HAS_TASK]->(t:Task {{status: 'DELAYED'}})
        RETURN t.id AS id, t.name AS name LIMIT 50
        """
    return "MATCH (n) RETURN n LIMIT 5"
