"""
Natural language query parser using Google Gemini AI.
Converts natural language queries to Firestore query structures.
"""
import json
import re
from typing import Dict, List, Any, Optional, Tuple
from app.config import Config
from app.utils.logger import setup_logger
from app.utils.validators import ValidationError, validate_field_name, validate_operator, validate_value

logger = setup_logger(__name__)


class QueryParser:
    """Parser for converting natural language to Firestore queries."""
    
    def __init__(self):
        self.gemini_model = Config.get_gemini_model()
        self.allowed_fields = Config.ALLOWED_FIELDS
        self.allowed_operators = Config.ALLOWED_OPERATORS
    
    def parse_query(self, natural_query: str, collection: Optional[str] = None) -> Dict[str, Any]:
        """
        Parse natural language query into Firestore query structure.
        
        Args:
            natural_query: Natural language query string
            collection: Optional collection name override
        
        Returns:
            Dictionary containing parsed query structure
        
        Raises:
            ValidationError: If query cannot be parsed or is invalid
        """
        try:
            logger.info(f"Parsing query: {natural_query}")
            
            # Generate structured query using Gemini
            structured_query = self._generate_structured_query(natural_query)
            
            # Validate and clean the generated query
            validated_query = self._validate_structured_query(structured_query)
            
            # Set collection if provided
            if collection:
                validated_query["collection"] = collection
            
            logger.info(f"Successfully parsed query: {validated_query}")
            return validated_query
            
        except Exception as e:
            logger.error(f"Failed to parse query '{natural_query}': {str(e)}")
            raise ValidationError(f"Failed to parse query: {str(e)}")
    
    def _generate_structured_query(self, natural_query: str) -> Dict[str, Any]:
        """
        Use Gemini AI to generate structured query from natural language.
        
        Args:
            natural_query: Natural language query
        
        Returns:
            Structured query dictionary
        """
        prompt = self._build_parsing_prompt(natural_query)
        
        try:
            response = self.gemini_model.generate_content(prompt)
            
            if not response.text:
                raise ValidationError("Gemini AI returned empty response")
            
            # Extract JSON from response
            structured_query = self._extract_json_from_response(response.text)
            
            return structured_query
            
        except Exception as e:
            logger.error(f"Gemini AI parsing failed: {str(e)}")
            raise ValidationError(f"AI parsing failed: {str(e)}")
    
    def _build_parsing_prompt(self, natural_query: str) -> str:
        """
        Build the prompt for Gemini AI to parse natural language queries.
        
        Args:
            natural_query: Natural language query
        
        Returns:
            Formatted prompt string
        """
        return f"""
You are a Firestore query parser. Convert the following natural language query into a structured Firestore query.

Natural Language Query: "{natural_query}"

Available Fields: {', '.join(self.allowed_fields)}
Available Operators: {', '.join(self.allowed_operators)}

Rules:
1. Return ONLY a valid JSON object
2. Use only the allowed fields and operators listed above
3. For "in" and "not-in" operators, the value must be an array
4. For "array-contains", the value must be a single element in an array
5. Default collection is "users" if not specified
6. Default limit is 100 if not specified
7. Order direction must be "asc" or "desc"
8. ALWAYS include "select_fields" array with only relevant fields based on the query context
9. For leetcode queries: include name, registerNumber, year, department, platformUrls.leetcode, platformData.leetcode.totalSolved
10. For codeforces queries: include name, registerNumber, department, platformUrls.codeforces, platformData.codeforces.rating
11. For department queries: include name, registerNumber, year, department, email
12. For contact queries: include name, phoneNumber, email
13. For general student queries: include name, registerNumber, department, year

Response Format:
{{
    "collection": "users",
    "conditions": [
        {{
            "field": "field_name",
            "operator": "==",
            "value": "field_value"
        }}
    ],
    "select_fields": ["field1", "field2", "field3"],
    "order_by": "field_name",
    "order_direction": "asc",
    "limit": 100
}}

Examples:
- "Find users with age greater than 25" → {{"collection": "users", "conditions": [{{"field": "age", "operator": ">", "value": 25}}], "select_fields": ["name", "age", "email"], "limit": 100}}
- "Get users with email containing @gmail.com" → {{"collection": "users", "conditions": [{{"field": "email", "operator": "==", "value": "@gmail.com"}}], "select_fields": ["name", "email", "phoneNumber"], "limit": 100}}
- "Find users with skills including Python" → {{"collection": "users", "conditions": [{{"field": "skills", "operator": "array-contains", "value": "Python"}}], "select_fields": ["name", "skills", "department"], "limit": 100}}
- "Show students of IT department" → {{"collection": "users", "conditions": [{{"field": "department", "operator": "==", "value": "IT"}}], "select_fields": ["name", "registerNumber", "year", "department", "email"], "limit": 100}}
- "Get phone number of student with registerNumber 312423205031" → {{"collection": "users", "conditions": [{{"field": "registerNumber", "operator": "==", "value": "312423205031"}}], "select_fields": ["name", "phoneNumber", "email"], "limit": 100}}
- "Who solved more than 200 leetcode problems" → {{"collection": "users", "conditions": [{{"field": "platformData.leetcode.totalSolved", "operator": ">", "value": 200}}], "select_fields": ["name", "registerNumber", "year", "department", "platformUrls.leetcode", "platformData.leetcode.totalSolved"], "limit": 100}}
- "Show AI department students" → {{"collection": "users", "conditions": [{{"field": "department", "operator": "==", "value": "AI"}}], "select_fields": ["name", "registerNumber", "year", "department", "email"], "limit": 100}}
- "Students with more than 500 leetcode problems" → {{"collection": "users", "conditions": [{{"field": "platformData.leetcode.totalSolved", "operator": ">", "value": 500}}], "select_fields": ["name", "registerNumber", "year", "department", "platformUrls.leetcode", "platformData.leetcode.totalSolved"], "limit": 100}}
- "Get students by roll number 23IT1207" → {{"collection": "users", "conditions": [{{"field": "rollNumber", "operator": "==", "value": "23IT1207"}}], "select_fields": ["name", "rollNumber", "registerNumber", "department", "email"], "limit": 100}}
- "Find students with codeforces rating above 1000" → {{"collection": "users", "conditions": [{{"field": "platformData.codeforces.rating", "operator": ">", "value": 1000}}], "select_fields": ["name", "registerNumber", "department", "platformUrls.codeforces", "platformData.codeforces.rating"], "limit": 100}}
- "Get all students from Technology college" → {{"collection": "users", "conditions": [{{"field": "college", "operator": "==", "value": "Technology"}}], "select_fields": ["name", "registerNumber", "department", "college", "year"], "limit": 100}}

Now parse this query: "{natural_query}"
"""
    
    def _extract_json_from_response(self, response_text: str) -> Dict[str, Any]:
        """
        Extract JSON from Gemini AI response text.
        
        Args:
            response_text: Raw response from Gemini AI
        
        Returns:
            Parsed JSON dictionary
        
        Raises:
            ValidationError: If JSON cannot be extracted or parsed
        """
        try:
            # Try to find JSON in the response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if not json_match:
                raise ValidationError("No JSON found in AI response")
            
            json_str = json_match.group(0)
            structured_query = json.loads(json_str)
            
            if not isinstance(structured_query, dict):
                raise ValidationError("AI response is not a valid JSON object")
            
            return structured_query
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {str(e)}")
            raise ValidationError(f"Invalid JSON in AI response: {str(e)}")
        except Exception as e:
            logger.error(f"Error extracting JSON: {str(e)}")
            raise ValidationError(f"Failed to extract JSON from response: {str(e)}")
    
    def _validate_structured_query(self, query: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and clean the structured query.
        
        Args:
            query: Raw structured query from AI
        
        Returns:
            Validated and cleaned query
        
        Raises:
            ValidationError: If query is invalid
        """
        # Ensure required fields
        if "collection" not in query:
            query["collection"] = "users"
        
        if "conditions" not in query:
            query["conditions"] = []
        
        if "limit" not in query:
            query["limit"] = 100
        
        # Validate collection name
        if not isinstance(query["collection"], str) or not query["collection"]:
            raise ValidationError("Collection name must be a non-empty string")
        
        # Validate conditions
        if not isinstance(query["conditions"], list):
            raise ValidationError("Conditions must be a list")
        
        # Validate each condition
        for i, condition in enumerate(query["conditions"]):
            if not isinstance(condition, dict):
                raise ValidationError(f"Condition {i} must be a dictionary")
            
            required_fields = ["field", "operator", "value"]
            for field in required_fields:
                if field not in condition:
                    raise ValidationError(f"Condition {i} missing field: {field}")
            
            # Validate field name
            validate_field_name(condition["field"])
            
            # Validate operator
            validate_operator(condition["operator"])
            
            # Validate value
            validate_value(condition["value"], condition["operator"])
        
        # Validate order_by if present
        if "order_by" in query and query["order_by"]:
            validate_field_name(query["order_by"])
        
        # Validate order_direction if present
        if "order_direction" in query and query["order_direction"]:
            if query["order_direction"] not in ["asc", "desc"]:
                raise ValidationError("Order direction must be 'asc' or 'desc'")
        
        # Validate limit
        if not isinstance(query["limit"], int) or query["limit"] < 1:
            raise ValidationError("Limit must be a positive integer")
        
        if query["limit"] > Config.MAX_QUERY_RESULTS:
            query["limit"] = Config.MAX_QUERY_RESULTS
        
        return query
    
    def _parse_simple_conditions(self, natural_query: str) -> List[Dict[str, Any]]:
        """
        Parse simple conditions from natural language (fallback method).
        
        Args:
            natural_query: Natural language query
        
        Returns:
            List of condition dictionaries
        """
        conditions = []
        query_lower = natural_query.lower()
        
        # Age conditions
        age_match = re.search(r'age\s+(greater than|more than|>)\s+(\d+)', query_lower)
        if age_match:
            conditions.append({
                "field": "age",
                "operator": ">",
                "value": int(age_match.group(2))
            })
        
        age_match = re.search(r'age\s+(less than|<)\s+(\d+)', query_lower)
        if age_match:
            conditions.append({
                "field": "age",
                "operator": "<",
                "value": int(age_match.group(2))
            })
        
        # Email conditions
        email_match = re.search(r'email.*?(@\w+\.\w+)', query_lower)
        if email_match:
            conditions.append({
                "field": "email",
                "operator": "==",
                "value": email_match.group(1)
            })
        
        # Skills conditions
        skills_match = re.search(r'skills.*?(python|javascript|java|react|node)', query_lower)
        if skills_match:
            conditions.append({
                "field": "skills",
                "operator": "array-contains",
                "value": [skills_match.group(1).title()]
            })
        
        return conditions


