"""
Tests for validation utilities.
"""
import pytest
from app.utils.validators import (
    ValidationError,
    validate_field_name,
    validate_operator,
    validate_value,
    validate_collection_name,
    validate_limit,
    validate_query_conditions,
    sanitize_query_string
)


class TestValidators:
    """Test cases for validation utilities."""
    
    def test_validate_field_name_success(self):
        """Test successful field name validation."""
        # Test allowed fields
        assert validate_field_name("name") is True
        assert validate_field_name("email") is True
        assert validate_field_name("stats.leetcode.solved") is True
        assert validate_field_name("stats.github.repos") is True
    
    def test_validate_field_name_invalid(self):
        """Test field name validation with invalid fields."""
        # Test empty field
        with pytest.raises(ValidationError, match="Field name must be a non-empty string"):
            validate_field_name("")
        
        # Test None field
        with pytest.raises(ValidationError, match="Field name must be a non-empty string"):
            validate_field_name(None)
        
        # Test non-string field
        with pytest.raises(ValidationError, match="Field name must be a non-empty string"):
            validate_field_name(123)
        
        # Test not allowed field
        with pytest.raises(ValidationError, match="Field 'invalid_field' is not allowed"):
            validate_field_name("invalid_field")
        
        # Test invalid format
        with pytest.raises(ValidationError, match="Invalid field name format"):
            validate_field_name("123invalid")
    
    def test_validate_operator_success(self):
        """Test successful operator validation."""
        # Test allowed operators
        assert validate_operator("==") is True
        assert validate_operator(">") is True
        assert validate_operator("<") is True
        assert validate_operator(">=") is True
        assert validate_operator("<=") is True
        assert validate_operator("!=") is True
        assert validate_operator("in") is True
        assert validate_operator("not-in") is True
        assert validate_operator("array-contains") is True
    
    def test_validate_operator_invalid(self):
        """Test operator validation with invalid operators."""
        # Test empty operator
        with pytest.raises(ValidationError, match="Operator must be a non-empty string"):
            validate_operator("")
        
        # Test None operator
        with pytest.raises(ValidationError, match="Operator must be a non-empty string"):
            validate_operator(None)
        
        # Test non-string operator
        with pytest.raises(ValidationError, match="Operator must be a non-empty string"):
            validate_operator(123)
        
        # Test not allowed operator
        with pytest.raises(ValidationError, match="Operator 'invalid_op' is not allowed"):
            validate_operator("invalid_op")
    
    def test_validate_value_success(self):
        """Test successful value validation."""
        # Test valid values for different operators
        assert validate_value("test", "==") is True
        assert validate_value(123, ">") is True
        assert validate_value(45.6, "<=") is True
        assert validate_value(["item1", "item2"], "in") is True
        assert validate_value(["single_item"], "array-contains") is True
    
    def test_validate_value_invalid(self):
        """Test value validation with invalid values."""
        # Test None value
        with pytest.raises(ValidationError, match="Value cannot be None"):
            validate_value(None, "==")
        
        # Test invalid value for array operators
        with pytest.raises(ValidationError, match="Value for operator 'in' must be a list or tuple"):
            validate_value("not_a_list", "in")
        
        # Test invalid value for array-contains
        with pytest.raises(ValidationError, match="Value for 'array-contains' operator must contain exactly one element"):
            validate_value(["item1", "item2"], "array-contains")
        
        # Test invalid value for comparison operators
        with pytest.raises(ValidationError, match="Value for operator '>' must be a number or string"):
            validate_value([], ">")
    
    def test_validate_collection_name_success(self):
        """Test successful collection name validation."""
        assert validate_collection_name("users") is True
        assert validate_collection_name("products") is True
        assert validate_collection_name("user_profiles") is True
        assert validate_collection_name("a") is True  # Single character
    
    def test_validate_collection_name_invalid(self):
        """Test collection name validation with invalid names."""
        # Test empty name
        with pytest.raises(ValidationError, match="Collection name must be a non-empty string"):
            validate_collection_name("")
        
        # Test None name
        with pytest.raises(ValidationError, match="Collection name must be a non-empty string"):
            validate_collection_name(None)
        
        # Test non-string name
        with pytest.raises(ValidationError, match="Collection name must be a non-empty string"):
            validate_collection_name(123)
        
        # Test invalid format
        with pytest.raises(ValidationError, match="Invalid collection name format"):
            validate_collection_name("123invalid")
        
        # Test too long name
        long_name = "a" * 101
        with pytest.raises(ValidationError, match="Collection name too long"):
            validate_collection_name(long_name)
    
    def test_validate_limit_success(self):
        """Test successful limit validation."""
        assert validate_limit(1) is True
        assert validate_limit(50) is True
        assert validate_limit(100) is True
    
    def test_validate_limit_invalid(self):
        """Test limit validation with invalid values."""
        # Test non-integer limit
        with pytest.raises(ValidationError, match="Limit must be an integer"):
            validate_limit("50")
        
        # Test zero limit
        with pytest.raises(ValidationError, match="Limit must be at least 1"):
            validate_limit(0)
        
        # Test negative limit
        with pytest.raises(ValidationError, match="Limit must be at least 1"):
            validate_limit(-1)
        
        # Test limit exceeding max (assuming max is 100)
        with pytest.raises(ValidationError, match="Limit cannot exceed"):
            validate_limit(1001)
    
    def test_validate_query_conditions_success(self):
        """Test successful query conditions validation."""
        conditions = [
            {"field": "name", "operator": "==", "value": "John"},
            {"field": "age", "operator": ">", "value": 25},
            {"field": "skills", "operator": "array-contains", "value": ["Python"]}
        ]
        
        assert validate_query_conditions(conditions) is True
    
    def test_validate_query_conditions_invalid(self):
        """Test query conditions validation with invalid conditions."""
        # Test non-list conditions
        with pytest.raises(ValidationError, match="Conditions must be a list"):
            validate_query_conditions("not_a_list")
        
        # Test invalid condition format
        with pytest.raises(ValidationError, match="Condition 0 must be a dictionary"):
            validate_query_conditions(["not_a_dict"])
        
        # Test missing required field
        with pytest.raises(ValidationError, match="Condition 0 missing required field: field"):
            validate_query_conditions([{"operator": "==", "value": "test"}])
        
        # Test invalid field name
        with pytest.raises(ValidationError, match="Field 'invalid_field' is not allowed"):
            validate_query_conditions([{"field": "invalid_field", "operator": "==", "value": "test"}])
    
    def test_sanitize_query_string_success(self):
        """Test successful query string sanitization."""
        # Test normal query
        result = sanitize_query_string("Find users with age greater than 25")
        assert result == "Find users with age greater than 25"
        
        # Test query with extra whitespace
        result = sanitize_query_string("  Find   users   with   age   greater   than   25  ")
        assert result == "Find users with age greater than 25"
        
        # Test empty query
        with pytest.raises(ValidationError, match="Query must be a non-empty string"):
            sanitize_query_string("")
        
        # Test None query
        with pytest.raises(ValidationError, match="Query must be a non-empty string"):
            sanitize_query_string(None)
        
        # Test non-string query
        with pytest.raises(ValidationError, match="Query must be a non-empty string"):
            sanitize_query_string(123)
        
        # Test too long query
        long_query = "a" * 1001
        with pytest.raises(ValidationError, match="Query too long"):
            sanitize_query_string(long_query)
        
        # Test query with dangerous content
        with pytest.raises(ValidationError, match="Query contains potentially dangerous content"):
            sanitize_query_string("Find users <script>alert('xss')</script>")
        
        with pytest.raises(ValidationError, match="Query contains potentially dangerous content"):
            sanitize_query_string("Find users javascript:alert('xss')")


