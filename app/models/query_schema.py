"""
Pydantic models for query request and response schemas.
"""
from typing import List, Dict, Any, Optional, Union
from pydantic import BaseModel, Field, validator
from enum import Enum


class QueryType(str, Enum):
    """Enumeration of supported query types."""
    SELECT = "select"
    WHERE = "where"
    ORDER_BY = "order_by"
    LIMIT = "limit"
    COMPLEX = "complex"


class QueryRequest(BaseModel):
    """Request model for natural language queries."""
    query: str = Field(..., description="Natural language query to convert to Firestore query")
    collection: Optional[str] = Field(None, description="Firestore collection name (optional)")
    max_results: Optional[int] = Field(100, ge=1, le=1000, description="Maximum number of results to return")
    
    @validator('query')
    def validate_query(cls, v):
        if not v or not v.strip():
            raise ValueError("Query cannot be empty")
        if len(v) > 1000:
            raise ValueError("Query too long (max 1000 characters)")
        return v.strip()


class FirestoreCondition(BaseModel):
    """Model for individual Firestore query conditions."""
    field: str = Field(..., description="Field name to query")
    operator: str = Field(..., description="Comparison operator")
    value: Union[str, int, float, bool, List[Any]] = Field(..., description="Value to compare against")
    
    @validator('operator')
    def validate_operator(cls, v):
        allowed_ops = ["==", ">", "<", ">=", "<=", "!=", "in", "not-in", "array-contains"]
        if v not in allowed_ops:
            raise ValueError(f"Operator must be one of: {', '.join(allowed_ops)}")
        return v


class FirestoreQuery(BaseModel):
    """Model for structured Firestore queries."""
    collection: str = Field(..., description="Firestore collection name")
    conditions: List[FirestoreCondition] = Field(default_factory=list, description="Query conditions")
    select_fields: Optional[List[str]] = Field(None, description="Fields to select from results")
    order_by: Optional[str] = Field(None, description="Field to order results by")
    order_direction: Optional[str] = Field("asc", description="Order direction (asc/desc)")
    limit: Optional[int] = Field(100, ge=1, le=1000, description="Maximum number of results")
    
    @validator('order_direction')
    def validate_order_direction(cls, v):
        if v and v not in ["asc", "desc"]:
            raise ValueError("Order direction must be 'asc' or 'desc'")
        return v


class QueryResponse(BaseModel):
    """Response model for query results."""
    success: bool = Field(..., description="Whether the query was successful")
    data: List[Dict[str, Any]] = Field(default_factory=list, description="Query results")
    firestore_query: Optional[FirestoreQuery] = Field(None, description="Generated Firestore query")
    natural_language: str = Field(..., description="Original natural language query")
    execution_time_ms: Optional[float] = Field(None, description="Query execution time in milliseconds")
    total_results: int = Field(0, description="Total number of results returned")
    error: Optional[str] = Field(None, description="Error message if query failed")


class HealthResponse(BaseModel):
    """Response model for health check endpoints."""
    status: str = Field(..., description="Service status")
    message: Optional[str] = Field(None, description="Status message")
    service: Optional[str] = Field(None, description="Service name")
    version: Optional[str] = Field(None, description="Service version")
