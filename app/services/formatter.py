"""
Response formatting utilities for query results.
"""
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
from app.utils.logger import setup_logger
from app.utils.firestore_json import ensure_json_serializable

logger = setup_logger(__name__)


class ResponseFormatter:
    """Formatter for API responses and query results."""
    
    @staticmethod
    def format_query_response(
        success: bool,
        data: List[Dict[str, Any]] = None,
        firestore_query: Optional[Dict[str, Any]] = None,
        natural_language: str = "",
        execution_time_ms: Optional[float] = None,
        error: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Format a standardized query response.
        
        Args:
            success: Whether the query was successful
            data: Query results data
            firestore_query: Generated Firestore query structure
            natural_language: Original natural language query
            execution_time_ms: Query execution time in milliseconds
            error: Error message if query failed
        
        Returns:
            Formatted response dictionary
        """
        response = {
            "success": success,
            "data": data or [],
            "natural_language": natural_language,
            "total_results": len(data) if data else 0,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        
        if firestore_query:
            response["firestore_query"] = firestore_query
        
        if execution_time_ms is not None:
            response["execution_time_ms"] = round(execution_time_ms, 2)
        
        if error:
            response["error"] = error
        
        # Ensure all data is JSON serializable
        return ensure_json_serializable(response)
    
    @staticmethod
    def format_error_response(
        error_message: str,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Format an error response.
        
        Args:
            error_message: Main error message
            error_code: Optional error code
            details: Optional additional error details
        
        Returns:
            Formatted error response dictionary
        """
        response = {
            "success": False,
            "error": error_message,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        
        if error_code:
            response["error_code"] = error_code
        
        if details:
            response["details"] = details
        
        return response
    
    @staticmethod
    def format_health_response(
        status: str = "ok",
        message: Optional[str] = None,
        service: Optional[str] = None,
        version: Optional[str] = None,
        checks: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Format a health check response.
        
        Args:
            status: Service status
            message: Optional status message
            service: Service name
            version: Service version
            checks: Optional health check details
        
        Returns:
            Formatted health response dictionary
        """
        response = {
            "status": status,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        
        if message:
            response["message"] = message
        
        if service:
            response["service"] = service
        
        if version:
            response["version"] = version
        
        if checks:
            response["checks"] = checks
        
        return response
    
    @staticmethod
    def sanitize_document_data(document_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize Firestore document data for API response.
        
        Args:
            document_data: Raw document data from Firestore
        
        Returns:
            Sanitized document data
        """
        if not isinstance(document_data, dict):
            return document_data
        
        sanitized = {}
        
        for key, value in document_data.items():
            # Convert Firestore-specific types to JSON-serializable types
            if hasattr(value, 'timestamp'):
                # Firestore timestamp
                sanitized[key] = value.timestamp()
            elif hasattr(value, 'to_dict'):
                # Nested document reference
                sanitized[key] = value.to_dict()
            elif isinstance(value, list):
                # Handle arrays
                sanitized[key] = [
                    ResponseFormatter.sanitize_document_data(item) 
                    if isinstance(item, dict) else item 
                    for item in value
                ]
            elif isinstance(value, dict):
                # Handle nested objects
                sanitized[key] = ResponseFormatter.sanitize_document_data(value)
            else:
                # Keep primitive types as-is
                sanitized[key] = value
        
        return sanitized
    
    @staticmethod
    def format_firestore_query_for_display(query_dict: Dict[str, Any]) -> str:
        """
        Format Firestore query structure for human-readable display.
        
        Args:
            query_dict: Firestore query dictionary
        
        Returns:
            Human-readable query string
        """
        if not query_dict:
            return "No query"
        
        parts = []
        
        # Collection
        collection = query_dict.get("collection", "unknown")
        parts.append(f"Collection: {collection}")
        
        # Conditions
        conditions = query_dict.get("conditions", [])
        if conditions:
            condition_strs = []
            for condition in conditions:
                field = condition.get("field", "unknown")
                operator = condition.get("operator", "unknown")
                value = condition.get("value", "unknown")
                condition_strs.append(f"{field} {operator} {value}")
            parts.append(f"Conditions: {' AND '.join(condition_strs)}")
        
        # Ordering
        order_by = query_dict.get("order_by")
        if order_by:
            order_direction = query_dict.get("order_direction", "asc")
            parts.append(f"Order by: {order_by} ({order_direction})")
        
        # Limit
        limit = query_dict.get("limit")
        if limit:
            parts.append(f"Limit: {limit}")
        
        return " | ".join(parts)
    
    @staticmethod
    def format_query_statistics(
        total_documents: int,
        execution_time_ms: float,
        query_complexity: str = "simple"
    ) -> Dict[str, Any]:
        """
        Format query execution statistics.
        
        Args:
            total_documents: Total number of documents processed
            execution_time_ms: Query execution time in milliseconds
            query_complexity: Complexity level of the query
        
        Returns:
            Formatted statistics dictionary
        """
        return {
            "total_documents": total_documents,
            "execution_time_ms": round(execution_time_ms, 2),
            "query_complexity": query_complexity,
            "documents_per_second": round(total_documents / (execution_time_ms / 1000), 2) if execution_time_ms > 0 else 0
        }


