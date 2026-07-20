import pytest
from unittest.mock import patch, MagicMock
from backend.graph.graph_service import GraphService
from backend.graph.connection import Neo4jConnection

@patch("backend.graph.connection.GraphDatabase.driver")
def test_neo4j_connection(mock_driver):
    mock_instance = MagicMock()
    mock_driver.return_value = mock_instance
    
    driver = Neo4jConnection.get_driver()
    assert driver is not None
    mock_driver.assert_called_once()
    mock_instance.verify_connectivity.assert_called_once()

@patch("backend.graph.graph_service.Neo4jConnection.get_driver")
def test_sync_project(mock_get_driver):
    mock_driver = MagicMock()
    mock_session = MagicMock()
    mock_driver.session.return_value.__enter__.return_value = mock_session
    mock_get_driver.return_value = mock_driver

    success = GraphService.sync_project(1, "Test Project", "PLANNING")
    
    assert success is True
    mock_session.run.assert_called_once()

@patch("backend.graph.graph_service.Neo4jConnection.get_driver")
def test_search_graph(mock_get_driver):
    mock_driver = MagicMock()
    mock_session = MagicMock()
    mock_driver.session.return_value.__enter__.return_value = mock_session
    mock_get_driver.return_value = mock_driver
    
    # Mocking return from neo4j
    mock_record = MagicMock()
    mock_record.data.return_value = {"id": "EQ-001", "name": "HVAC"}
    mock_session.run.return_value = [mock_record]

    results = GraphService.search_graph("find_equipment", {"project_id": 1})
    
    assert len(results) == 1
    assert results[0]["id"] == "EQ-001"
