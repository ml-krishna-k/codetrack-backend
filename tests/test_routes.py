"""
Tests for API routes functionality.
"""
import pytest
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient
from app.main import app
from app.models.query_schema import QueryRequest


class TestQueryRoutes:
    """Test cases for query API routes."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.client = TestClient(app)
    
    @patch('app.routes.query_routes.firestore_service')
    @patch('app.routes.query_routes.query_parser')
    def test_execute_query_success(self, mock_parser, mock_firestore):
        """Test successful query execution."""
        # Mock parser response
        mock_parser.parse_query.return_value = {
            "collection": "users",
            "conditions": [{"field": "age", "operator": ">", "value": 25}],
            "limit": 100
        }
        
        # Mock Firestore response
        mock_firestore.execute_query.return_value = [
            {"name": "John", "age": 30, "_id": "doc1"},
            {"name": "Jane", "age": 28, "_id": "doc2"}
        ]
        
        # Make request
        request_data = {
            "query": "Find users with age greater than 25",
            "max_results": 50
        }
        
        response = self.client.post("/api/v1/query", json=request_data)
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["data"]) == 2
        assert data["total_results"] == 2
        assert data["natural_language"] == "Find users with age greater than 25"
        assert "execution_time_ms" in data
        assert "firestore_query" in data
    
    @patch('app.routes.query_routes.query_parser')
    def test_execute_query_validation_error(self, mock_parser):
        """Test query execution with validation error."""
        # Mock parser to raise validation error
        mock_parser.parse_query.side_effect = Exception("Invalid query format")
        
        request_data = {
            "query": "Invalid query",
            "max_results": 50
        }
        
        response = self.client.post("/api/v1/query", json=request_data)
        
        assert response.status_code == 400
        data = response.json()
        assert data["detail"]["success"] is False
        assert "error" in data["detail"]
    
    def test_execute_query_invalid_request(self):
        """Test query execution with invalid request data."""
        request_data = {
            "query": "",  # Empty query
            "max_results": 50
        }
        
        response = self.client.post("/api/v1/query", json=request_data)
        
        assert response.status_code == 422  # Validation error
    
    @patch('app.routes.query_routes.firestore_service')
    def test_health_check_success(self, mock_firestore):
        """Test successful health check."""
        # Mock Firestore connection
        mock_firestore.test_connection.return_value = {
            "connected": True,
            "collections_count": 5
        }
        
        # Mock config validation
        with patch('app.routes.query_routes.Config.validate_config', return_value=True):
            with patch('app.routes.query_routes.Config.GEMINI_API_KEY', 'test-key'):
                response = self.client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["service"] == "firestore-gemini-api"
        assert data["version"] == "1.0.0"
        assert "checks" in data
    
    @patch('app.routes.query_routes.firestore_service')
    def test_health_check_degraded(self, mock_firestore):
        """Test health check with degraded service."""
        # Mock Firestore connection failure
        mock_firestore.test_connection.return_value = {
            "connected": False,
            "error": "Connection failed"
        }
        
        # Mock config validation
        with patch('app.routes.query_routes.Config.validate_config', return_value=True):
            with patch('app.routes.query_routes.Config.GEMINI_API_KEY', 'test-key'):
                response = self.client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "degraded"
        assert data["checks"]["firestore"] == "error"
    
    @patch('app.routes.query_routes.firestore_service')
    def test_get_collection_info_success(self, mock_firestore):
        """Test successful collection info retrieval."""
        mock_firestore.get_collection_info.return_value = {
            "collection": "users",
            "exists": True,
            "sample_fields": ["name", "age", "email"],
            "estimated_document_count": 150
        }
        
        response = self.client.get("/api/v1/collections/users/info")
        
        assert response.status_code == 200
        data = response.json()
        assert data["collection"] == "users"
        assert data["exists"] is True
        assert "name" in data["sample_fields"]
    
    @patch('app.routes.query_routes.firestore_service')
    def test_get_collection_info_not_found(self, mock_firestore):
        """Test collection info for non-existent collection."""
        mock_firestore.get_collection_info.side_effect = Exception("Collection not found")
        
        response = self.client.get("/api/v1/collections/nonexistent/info")
        
        assert response.status_code == 500
        data = response.json()
        assert "error" in data["detail"]
    
    @patch('app.routes.query_routes.firestore_service')
    def test_list_collections_success(self, mock_firestore):
        """Test successful collections listing."""
        mock_firestore.test_connection.return_value = {
            "connected": True,
            "collections": ["users", "products", "orders"],
            "collections_count": 3
        }
        
        response = self.client.get("/api/v1/collections")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_count"] == 3
        assert "users" in data["collections"]
        assert "products" in data["collections"]
    
    @patch('app.routes.query_routes.firestore_service')
    def test_list_collections_connection_failed(self, mock_firestore):
        """Test collections listing with connection failure."""
        mock_firestore.test_connection.return_value = {
            "connected": False,
            "error": "Connection failed"
        }
        
        response = self.client.get("/api/v1/collections")
        
        assert response.status_code == 503
        data = response.json()
        assert "error" in data["detail"]
    
    @patch('app.routes.query_routes.firestore_service')
    def test_get_document_success(self, mock_firestore):
        """Test successful document retrieval."""
        mock_firestore.get_document_by_id.return_value = {
            "name": "John Doe",
            "age": 30,
            "email": "john@example.com",
            "_id": "doc123"
        }
        
        response = self.client.get("/api/v1/document/users/doc123")
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "John Doe"
        assert data["_id"] == "doc123"
    
    @patch('app.routes.query_routes.firestore_service')
    def test_get_document_not_found(self, mock_firestore):
        """Test document retrieval when document doesn't exist."""
        mock_firestore.get_document_by_id.return_value = None
        
        response = self.client.get("/api/v1/document/users/nonexistent")
        
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"]["error"]
    
    def test_root_endpoint(self):
        """Test root endpoint."""
        response = self.client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "Firestore Query API with Gemini" in data["message"]
    
    def test_health_endpoint(self):
        """Test health endpoint."""
        response = self.client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["service"] == "firestore-gemini-api"


