"""
Tests for Firestore service functionality.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from app.services.firestore_service import FirestoreService
from app.utils.validators import ValidationError


class TestFirestoreService:
    """Test cases for FirestoreService."""
    
    def setup_method(self):
        """Set up test fixtures."""
        with patch('app.services.firestore_service.Config.get_firestore_client') as mock_client:
            mock_client.return_value = Mock()
            self.service = FirestoreService()
    
    def test_execute_query_success(self):
        """Test successful query execution."""
        # Mock document data
        mock_doc1 = Mock()
        mock_doc1.id = "doc1"
        mock_doc1.to_dict.return_value = {"name": "John", "age": 30}
        
        mock_doc2 = Mock()
        mock_doc2.id = "doc2"
        mock_doc2.to_dict.return_value = {"name": "Jane", "age": 25}
        
        # Mock query stream
        mock_query = Mock()
        mock_query.stream.return_value = [mock_doc1, mock_doc2]
        
        # Mock collection reference
        mock_collection = Mock()
        mock_collection.where.return_value = mock_query
        mock_collection.order_by.return_value = mock_query
        mock_collection.limit.return_value = mock_query
        
        self.service.client.collection.return_value = mock_collection
        
        # Execute query
        conditions = [{"field": "age", "operator": ">", "value": 20}]
        results = self.service.execute_query(
            collection="users",
            conditions=conditions,
            order_by="age",
            order_direction="asc",
            limit=10
        )
        
        # Assertions
        assert len(results) == 2
        assert results[0]["name"] == "John"
        assert results[0]["_id"] == "doc1"
        assert results[1]["name"] == "Jane"
        assert results[1]["_id"] == "doc2"
    
    def test_execute_query_invalid_collection(self):
        """Test query execution with invalid collection name."""
        with pytest.raises(ValidationError, match="Collection name must be a non-empty string"):
            self.service.execute_query(collection="")
    
    def test_execute_query_invalid_limit(self):
        """Test query execution with invalid limit."""
        with pytest.raises(ValidationError, match="Limit must be at least 1"):
            self.service.execute_query(collection="users", limit=0)
    
    def test_build_query_conditions(self):
        """Test query building with various conditions."""
        mock_collection = Mock()
        mock_query = Mock()
        mock_collection.where.return_value = mock_query
        mock_collection.order_by.return_value = mock_query
        mock_collection.limit.return_value = mock_query
        
        conditions = [
            {"field": "age", "operator": ">", "value": 25},
            {"field": "name", "operator": "==", "value": "John"},
            {"field": "skills", "operator": "array-contains", "value": ["Python"]}
        ]
        
        query = self.service._build_query(
            mock_collection,
            conditions,
            "age",
            "desc",
            50
        )
        
        # Verify where conditions were applied
        assert mock_collection.where.call_count == 3
        assert mock_query.order_by.called
        assert mock_query.limit.called
    
    def test_get_collection_info_success(self):
        """Test successful collection info retrieval."""
        # Mock document
        mock_doc = Mock()
        mock_doc.to_dict.return_value = {"name": "John", "age": 30}
        
        # Mock collection
        mock_collection = Mock()
        mock_collection.limit.return_value.stream.return_value = [mock_doc]
        
        self.service.client.collection.return_value = mock_collection
        
        info = self.service.get_collection_info("users")
        
        assert info["collection"] == "users"
        assert info["exists"] is True
        assert "name" in info["sample_fields"]
        assert "age" in info["sample_fields"]
    
    def test_get_collection_info_empty_collection(self):
        """Test collection info for empty collection."""
        # Mock empty collection
        mock_collection = Mock()
        mock_collection.limit.return_value.stream.return_value = []
        
        self.service.client.collection.return_value = mock_collection
        
        info = self.service.get_collection_info("empty_collection")
        
        assert info["collection"] == "empty_collection"
        assert info["exists"] is False
        assert info["sample_fields"] == []
    
    def test_test_connection_success(self):
        """Test successful connection test."""
        # Mock collections
        mock_collection1 = Mock()
        mock_collection1.id = "users"
        mock_collection2 = Mock()
        mock_collection2.id = "products"
        
        self.service.client.collections.return_value = [mock_collection1, mock_collection2]
        
        status = self.service.test_connection()
        
        assert status["connected"] is True
        assert status["project_id"] is not None
        assert status["collections_count"] == 2
        assert "users" in status["collections"]
        assert "products" in status["collections"]
    
    def test_test_connection_failure(self):
        """Test connection test failure."""
        # Mock connection failure
        self.service.client.collections.side_effect = Exception("Connection failed")
        
        status = self.service.test_connection()
        
        assert status["connected"] is False
        assert "error" in status
        assert "Connection failed" in status["error"]
    
    def test_get_document_by_id_success(self):
        """Test successful document retrieval by ID."""
        # Mock document
        mock_doc = Mock()
        mock_doc.exists = True
        mock_doc.id = "doc123"
        mock_doc.to_dict.return_value = {"name": "John", "age": 30}
        
        # Mock document reference
        mock_doc_ref = Mock()
        mock_doc_ref.get.return_value = mock_doc
        
        # Mock collection
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        
        self.service.client.collection.return_value = mock_collection
        
        document = self.service.get_document_by_id("users", "doc123")
        
        assert document is not None
        assert document["name"] == "John"
        assert document["_id"] == "doc123"
    
    def test_get_document_by_id_not_found(self):
        """Test document retrieval when document doesn't exist."""
        # Mock non-existent document
        mock_doc = Mock()
        mock_doc.exists = False
        
        # Mock document reference
        mock_doc_ref = Mock()
        mock_doc_ref.get.return_value = mock_doc
        
        # Mock collection
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        
        self.service.client.collection.return_value = mock_collection
        
        document = self.service.get_document_by_id("users", "nonexistent")
        
        assert document is None
    
    def test_get_document_by_id_invalid_id(self):
        """Test document retrieval with invalid ID."""
        with pytest.raises(ValidationError, match="Document ID must be a non-empty string"):
            self.service.get_document_by_id("users", "")


