"""
Validation utilities for Firestore queries and data.
"""
import re
from typing import List, Dict, Any, Optional, Union
from app.config import Config
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def validate_field_name(field: str) -> bool:
    """
    Validate if a field name is allowed for Firestore queries.
    
    Args:
        field: Field name to validate
    
    Returns:
        True if field is allowed, False otherwise
    
    Raises:
        ValidationError: If field is not allowed
    """
    if not field or not isinstance(field, str):
        raise ValidationError("Field name must be a non-empty string")
    
    # Check if field is in allowed fields
    if field not in Config.ALLOWED_FIELDS:
        logger.warning(f"Field '{field}' is not in allowed fields list")
        raise ValidationError(f"Field '{field}' is not allowed. Allowed fields: {', '.join(Config.ALLOWED_FIELDS)}")
    
    # Check for valid field name pattern (alphanumeric, dots, underscores)
    if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_.]*$', field):
        raise ValidationError(f"Invalid field name format: '{field}'")
    
    return True


def validate_operator(operator: str) -> bool:
    """
    Validate if an operator is allowed for Firestore queries.
    
    Args:
        operator: Operator to validate
    
    Returns:
        True if operator is allowed, False otherwise
    
    Raises:
        ValidationError: If operator is not allowed
    """
    if not operator or not isinstance(operator, str):
        raise ValidationError("Operator must be a non-empty string")
    
    if operator not in Config.ALLOWED_OPERATORS:
        raise ValidationError(f"Operator '{operator}' is not allowed. Allowed operators: {', '.join(Config.ALLOWED_OPERATORS)}")
    
    return True


def validate_value(value: Any, operator: str) -> bool:
    """
    Validate if a value is appropriate for the given operator.
    
    Args:
        value: Value to validate
        operator: Operator being used
    
    Returns:
        True if value is valid, False otherwise
    
    Raises:
        ValidationError: If value is not valid for the operator
    """
    if value is None:
        raise ValidationError("Value cannot be None")
    
    # For array operators, value should be a list
    if operator in ["in", "not-in", "array-contains"]:
        if not isinstance(value, (list, tuple)):
            raise ValidationError(f"Value for operator '{operator}' must be a list or tuple")
        if operator == "array-contains" and len(value) != 1:
            raise ValidationError("Value for 'array-contains' operator must contain exactly one element")
    
    # For comparison operators, value should be comparable
    if operator in [">", "<", ">=", "<="]:
        if not isinstance(value, (int, float, str)):
            raise ValidationError(f"Value for operator '{operator}' must be a number or string")
    
    return True


def validate_collection_name(collection: str) -> bool:
    """
    Validate Firestore collection name.
    
    Args:
        collection: Collection name to validate
    
    Returns:
        True if collection name is valid, False otherwise
    
    Raises:
        ValidationError: If collection name is invalid
    """
    if not collection or not isinstance(collection, str):
        raise ValidationError("Collection name must be a non-empty string")
    
    # Check for valid collection name pattern
    if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', collection):
        raise ValidationError(f"Invalid collection name format: '{collection}'")
    
    # Check length
    if len(collection) > 100:
        raise ValidationError("Collection name too long (max 100 characters)")
    
    return True


def validate_limit(limit: int) -> bool:
    """
    Validate query limit.
    
    Args:
        limit: Limit value to validate
    
    Returns:
        True if limit is valid, False otherwise
    
    Raises:
        ValidationError: If limit is invalid
    """
    if not isinstance(limit, int):
        raise ValidationError("Limit must be an integer")
    
    if limit < 1:
        raise ValidationError("Limit must be at least 1")
    
    if limit > Config.MAX_QUERY_RESULTS:
        raise ValidationError(f"Limit cannot exceed {Config.MAX_QUERY_RESULTS}")
    
    return True


def validate_query_conditions(conditions: List[Dict[str, Any]]) -> bool:
    """
    Validate a list of query conditions.
    
    Args:
        conditions: List of condition dictionaries
    
    Returns:
        True if all conditions are valid, False otherwise
    
    Raises:
        ValidationError: If any condition is invalid
    """
    if not isinstance(conditions, list):
        raise ValidationError("Conditions must be a list")
    
    for i, condition in enumerate(conditions):
        if not isinstance(condition, dict):
            raise ValidationError(f"Condition {i} must be a dictionary")
        
        required_fields = ["field", "operator", "value"]
        for field in required_fields:
            if field not in condition:
                raise ValidationError(f"Condition {i} missing required field: {field}")
        
        # Validate each component
        validate_field_name(condition["field"])
        validate_operator(condition["operator"])
        validate_value(condition["value"], condition["operator"])
    
    return True


def sanitize_query_string(query: str) -> str:
    """
    Sanitize natural language query string.
    
    Args:
        query: Raw query string
    
    Returns:
        Sanitized query string
    
    Raises:
        ValidationError: If query cannot be sanitized
    """
    if not query or not isinstance(query, str):
        raise ValidationError("Query must be a non-empty string")
    
    # Remove extra whitespace
    sanitized = " ".join(query.strip().split())
    
    # Check length
    if len(sanitized) > 1000:
        raise ValidationError("Query too long (max 1000 characters)")
    
    # Check for potentially dangerous patterns
    dangerous_patterns = [
        r'<script.*?>',
        r'javascript:',
        r'data:',
        r'vbscript:',
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, sanitized, re.IGNORECASE):
            raise ValidationError("Query contains potentially dangerous content")
    
    return sanitized


