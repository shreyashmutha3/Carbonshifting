import logging
from typing import Dict, Any, List
from .connection import Neo4jConnection
from .queries import create_project_query, link_document_to_project_query, search_graph_by_intent

logger = logging.getLogger(__name__)

class GraphService:
    @staticmethod
    def sync_project(project_id: int, name: str, status: str) -> bool:
        """Syncs a project from Postgres to Neo4j"""
        driver = Neo4jConnection.get_driver()
        with driver.session() as session:
            try:
                session.run(create_project_query(project_id, name, status))
                logger.info(f"Synced project {project_id} to graph")
                return True
            except Exception as e:
                logger.error(f"Error syncing project: {e}")
                return False

    @staticmethod
    def sync_document(doc_id: int, project_id: int, filename: str) -> bool:
        """Syncs a document and links it to a project"""
        driver = Neo4jConnection.get_driver()
        with driver.session() as session:
            try:
                session.run(link_document_to_project_query(doc_id, project_id, filename))
                logger.info(f"Synced document {doc_id} to project {project_id} in graph")
                return True
            except Exception as e:
                logger.error(f"Error syncing document: {e}")
                return False

    @staticmethod
    def search_graph(intent: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Queries the graph based on intent and returns structured JSON"""
        driver = Neo4jConnection.get_driver()
        query = search_graph_by_intent(intent, context)
        results = []
        with driver.session() as session:
            try:
                records = session.run(query)
                for record in records:
                    results.append(record.data())
            except Exception as e:
                logger.error(f"Graph search error: {e}")
        return results

    @staticmethod
    def get_digital_twin_summary(project_id: int) -> Dict[str, Any]:
        """Fetches the digital twin summary for a project"""
        # Mock logic, typically multiple cypher queries to aggregate health and status
        return {
            "project_id": project_id,
            "status": "ON_TRACK",
            "health_score": 92,
            "completion_percent": 35,
            "active_issues": 12,
            "delayed_tasks": 3
        }
