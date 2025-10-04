"""
Firestore service for executing queries and managing data.
"""
import time
from typing import List, Dict, Any, Optional
from google.cloud import firestore
from google.cloud.firestore import Query
from app.config import Config
from app.utils.logger import setup_logger
from app.utils.validators import ValidationError, validate_collection_name, validate_limit
from app.utils.firestore_json import sanitize_document_data
from app.services.formatter import ResponseFormatter

logger = setup_logger(__name__)


class FirestoreService:
    """Service for interacting with Firestore database."""
    
    def __init__(self):
        self.client = Config.get_firestore_client()
        self.project_id = Config.FIREBASE_PROJECT_ID
    
    def execute_query(
        self,
        collection: str,
        conditions: List[Dict[str, Any]] = None,
        order_by: Optional[str] = None,
        order_direction: str = "asc",
        limit: int = 100,
        select_fields: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Execute a Firestore query with the given parameters.
        
        Args:
            collection: Firestore collection name
            conditions: List of query conditions
            order_by: Field to order results by
            order_direction: Order direction (asc/desc)
            limit: Maximum number of results
            select_fields: List of fields to select from results
        
        Returns:
            List of document data dictionaries with selected fields only
        
        Raises:
            ValidationError: If query parameters are invalid
        """
        start_time = time.time()
        
        try:
            logger.info(f"Executing query on collection '{collection}' with {len(conditions or [])} conditions")
            
            # Validate inputs
            validate_collection_name(collection)
            validate_limit(limit)
            
            # Get collection reference
            collection_ref = self.client.collection(collection)
            
            # Build query
            query = self._build_query(
                collection_ref,
                conditions or [],
                order_by,
                order_direction,
                limit
            )
            
            # Execute query
            docs = query.stream()
            
            # Process results
            results = []
            for doc in docs:
                doc_data = doc.to_dict()
                doc_data["_id"] = doc.id  # Add document ID
                
                # Filter fields if select_fields is specified
                if select_fields:
                    filtered_data = self._filter_fields(doc_data, select_fields)
                    results.append(sanitize_document_data(filtered_data))
                else:
                    results.append(sanitize_document_data(doc_data))
            
            execution_time = (time.time() - start_time) * 1000
            logger.info(f"Query executed successfully: {len(results)} results in {execution_time:.2f}ms")
            
            return results
            
        except Exception as e:
            execution_time = (time.time() - start_time) * 1000
            logger.error(f"Query execution failed after {execution_time:.2f}ms: {str(e)}")
            raise ValidationError(f"Query execution failed: {str(e)}")
    
    def _filter_fields(self, doc_data: Dict[str, Any], select_fields: List[str]) -> Dict[str, Any]:
        """
        Filter document data to include only selected fields.
        
        Args:
            doc_data: Original document data
            select_fields: List of field paths to include
        
        Returns:
            Filtered document data with only selected fields
        """
        filtered_data = {"_id": doc_data.get("_id")}  # Always include document ID
        
        for field_path in select_fields:
            if field_path == "_id":
                continue  # Already included
            
            # Handle nested field paths (e.g., "platformData.leetcode.totalSolved")
            if "." in field_path:
                value = self._get_nested_value(doc_data, field_path)
                if value is not None:
                    self._set_nested_value(filtered_data, field_path, value)
            else:
                # Simple field
                if field_path in doc_data:
                    filtered_data[field_path] = doc_data[field_path]
        
        return filtered_data
    
    def _get_nested_value(self, data: Dict[str, Any], field_path: str) -> Any:
        """
        Get value from nested dictionary using dot notation.
        
        Args:
            data: Dictionary to search in
            field_path: Dot-separated field path
        
        Returns:
            Value at the specified path or None if not found
        """
        keys = field_path.split(".")
        current = data
        
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return None
        
        return current
    
    def _set_nested_value(self, data: Dict[str, Any], field_path: str, value: Any) -> None:
        """
        Set value in nested dictionary using dot notation.
        
        Args:
            data: Dictionary to set value in
            field_path: Dot-separated field path
            value: Value to set
        """
        keys = field_path.split(".")
        current = data
        
        # Navigate to the parent of the target key
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        # Set the final value
        current[keys[-1]] = value
    
    def _build_query(
        self,
        collection_ref,
        conditions: List[Dict[str, Any]],
        order_by: Optional[str],
        order_direction: str,
        limit: int
    ) -> Query:
        """
        Build a Firestore query from conditions and parameters.
        
        Args:
            collection_ref: Firestore collection reference
            conditions: List of query conditions
            order_by: Field to order by
            order_direction: Order direction
            limit: Result limit
        
        Returns:
            Configured Firestore query
        """
        query = collection_ref
        
        # Apply conditions
        for condition in conditions:
            field = condition["field"]
            operator = condition["operator"]
            value = condition["value"]
            
            # Map operators to Firestore methods
            if operator == "==":
                query = query.where(field, "==", value)
            elif operator == ">":
                query = query.where(field, ">", value)
            elif operator == "<":
                query = query.where(field, "<", value)
            elif operator == ">=":
                query = query.where(field, ">=", value)
            elif operator == "<=":
                query = query.where(field, "<=", value)
            elif operator == "!=":
                query = query.where(field, "!=", value)
            elif operator == "in":
                query = query.where(field, "in", value)
            elif operator == "not-in":
                query = query.where(field, "not-in", value)
            elif operator == "array-contains":
                query = query.where(field, "array-contains", value[0] if isinstance(value, list) else value)
            else:
                raise ValidationError(f"Unsupported operator: {operator}")
        
        # Apply ordering
        if order_by:
            direction = firestore.Query.ASCENDING if order_direction == "asc" else firestore.Query.DESCENDING
            query = query.order_by(order_by, direction=direction)
        
        # Apply limit
        query = query.limit(limit)
        
        return query
    
    def get_collection_info(self, collection: str) -> Dict[str, Any]:
        """
        Get information about a Firestore collection.
        
        Args:
            collection: Collection name
        
        Returns:
            Dictionary with collection information
        
        Raises:
            ValidationError: If collection doesn't exist or is inaccessible
        """
        try:
            validate_collection_name(collection)
            
            collection_ref = self.client.collection(collection)
            
            # Get a sample document to understand structure
            docs = collection_ref.limit(1).stream()
            sample_doc = next(docs, None)
            
            info = {
                "collection": collection,
                "exists": sample_doc is not None,
                "sample_fields": list(sample_doc.to_dict().keys()) if sample_doc else []
            }
            
            # Try to get document count (this might be expensive for large collections)
            try:
                count = len(list(collection_ref.limit(1000).stream()))
                info["estimated_document_count"] = count
                info["count_limited"] = count == 1000
            except Exception:
                info["estimated_document_count"] = "unknown"
                info["count_limited"] = False
            
            return info
            
        except Exception as e:
            logger.error(f"Failed to get collection info for '{collection}': {str(e)}")
            raise ValidationError(f"Failed to get collection info: {str(e)}")
    
    def test_connection(self) -> Dict[str, Any]:
        """
        Test the Firestore connection and return status information.
        
        Returns:
            Dictionary with connection status
        """
        try:
            # Try to list collections (this is a lightweight operation)
            collections = list(self.client.collections())
            
            return {
                "connected": True,
                "project_id": self.project_id,
                "collections_count": len(collections),
                "collections": [col.id for col in collections[:10]]  # Limit to first 10
            }
            
        except Exception as e:
            logger.error(f"Firestore connection test failed: {str(e)}")
            return {
                "connected": False,
                "error": str(e),
                "project_id": self.project_id
            }
    
    def get_document_by_id(self, collection: str, document_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific document by its ID.
        
        Args:
            collection: Collection name
            document_id: Document ID
        
        Returns:
            Document data or None if not found
        
        Raises:
            ValidationError: If parameters are invalid
        """
        try:
            validate_collection_name(collection)
            
            if not document_id or not isinstance(document_id, str):
                raise ValidationError("Document ID must be a non-empty string")
            
            doc_ref = self.client.collection(collection).document(document_id)
            doc = doc_ref.get()
            
            if doc.exists:
                doc_data = doc.to_dict()
                doc_data["_id"] = doc.id
                return ResponseFormatter.sanitize_document_data(doc_data)
            else:
                return None
                
        except Exception as e:
            logger.error(f"Failed to get document {document_id} from {collection}: {str(e)}")
            raise ValidationError(f"Failed to get document: {str(e)}")


