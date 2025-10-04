"""
Utility for converting Firestore documents to clean JSON.
Handles nested objects, timestamps, and other Firestore-specific types.
"""
import json
from datetime import datetime
from typing import Any, Dict, List, Union
from google.cloud.firestore import DocumentSnapshot
from google.cloud.firestore_v1.base_document import DocumentSnapshot as BaseDocumentSnapshot


def convert_firestore_to_json(data: Any) -> Any:
    """
    Convert Firestore document data to clean JSON-serializable format.
    
    Args:
        data: Firestore document data (dict, list, or primitive)
    
    Returns:
        JSON-serializable data with all Firestore types converted
    """
    if isinstance(data, dict):
        return {key: convert_firestore_to_json(value) for key, value in data.items()}
    elif isinstance(data, list):
        return [convert_firestore_to_json(item) for item in data]
    elif isinstance(data, datetime):
        # Convert Firestore timestamps to ISO format strings
        return data.isoformat()
    elif hasattr(data, '__dict__'):
        # Handle Firestore-specific objects
        try:
            # Try to convert to dict first
            if hasattr(data, 'to_dict'):
                return convert_firestore_to_json(data.to_dict())
            else:
                return str(data)
        except:
            return str(data)
    else:
        # Return primitive types as-is (str, int, float, bool, None)
        return data


def sanitize_document_data(doc_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Sanitize Firestore document data for API responses.
    
    Args:
        doc_data: Raw Firestore document data
    
    Returns:
        Clean JSON-serializable document data
    """
    if not isinstance(doc_data, dict):
        return doc_data
    
    # Convert all Firestore types to JSON-serializable types
    sanitized = convert_firestore_to_json(doc_data)
    
    # Ensure _id is always present and is a string
    if '_id' in sanitized and sanitized['_id'] is not None:
        sanitized['_id'] = str(sanitized['_id'])
    
    return sanitized


def process_query_results(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Process a list of Firestore query results for API responses.
    
    Args:
        results: List of raw Firestore document data
    
    Returns:
        List of clean JSON-serializable document data
    """
    return [sanitize_document_data(doc) for doc in results]


def ensure_json_serializable(data: Any) -> Any:
    """
    Ensure data is JSON serializable by converting all non-serializable types.
    
    Args:
        data: Data to make JSON serializable
    
    Returns:
        JSON-serializable data
    """
    try:
        # Test if data is already JSON serializable
        json.dumps(data)
        return data
    except (TypeError, ValueError):
        # Convert to JSON-serializable format
        return convert_firestore_to_json(data)
