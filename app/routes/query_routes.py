"""
API routes for query operations.
"""
import time
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.responses import JSONResponse
from app.models.query_schema import QueryRequest, QueryResponse, HealthResponse
from app.services.query_parser import QueryParser
from app.services.firestore_service import FirestoreService
from app.services.formatter import ResponseFormatter
from app.utils.validators import ValidationError, sanitize_query_string
from app.utils.logger import setup_logger
from app.config import Config

logger = setup_logger(__name__)

# Initialize router
router = APIRouter()

# Initialize services
query_parser = QueryParser()
firestore_service = FirestoreService()


@router.post("/query", response_model=QueryResponse)
async def execute_natural_language_query(request: QueryRequest) -> QueryResponse:
    """
    Execute a natural language query and return Firestore results.
    
    Args:
        request: Query request containing natural language query
    
    Returns:
        QueryResponse with results and metadata
    
    Raises:
        HTTPException: If query execution fails
    """
    start_time = time.time()
    
    try:
        logger.info(f"Received query request: {request.query}")
        
        # Sanitize the query
        sanitized_query = sanitize_query_string(request.query)
        
        # Parse natural language to structured query
        structured_query = query_parser.parse_query(
            sanitized_query,
            request.collection
        )
        
        # Execute Firestore query
        results = firestore_service.execute_query(
            collection=structured_query["collection"],
            conditions=structured_query.get("conditions", []),
            order_by=structured_query.get("order_by"),
            order_direction=structured_query.get("order_direction", "asc"),
            limit=request.max_results or structured_query.get("limit", 100),
            select_fields=structured_query.get("select_fields")
        )
        
        execution_time = (time.time() - start_time) * 1000
        
        # Format response
        response_data = ResponseFormatter.format_query_response(
            success=True,
            data=results,
            firestore_query=structured_query,
            natural_language=request.query,
            execution_time_ms=execution_time
        )
        
        logger.info(f"Query completed successfully: {len(results)} results in {execution_time:.2f}ms")
        
        return QueryResponse(**response_data)
        
    except ValidationError as e:
        execution_time = (time.time() - start_time) * 1000
        logger.warning(f"Query validation failed: {str(e)}")
        
        error_response = ResponseFormatter.format_error_response(
            error_message=str(e),
            error_code="VALIDATION_ERROR"
        )
        
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_response
        )
        
    except Exception as e:
        execution_time = (time.time() - start_time) * 1000
        logger.error(f"Query execution failed: {str(e)}")
        
        error_response = ResponseFormatter.format_error_response(
            error_message="Internal server error occurred while processing query",
            error_code="INTERNAL_ERROR"
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response
        )


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Comprehensive health check endpoint.
    
    Returns:
        HealthResponse with service status and checks
    """
    try:
        # Test configuration
        config_valid = Config.validate_config()
        
        # Test Firestore connection
        firestore_status = firestore_service.test_connection()
        
        # Test Gemini connection (basic)
        gemini_status = {"connected": bool(Config.GEMINI_API_KEY)}
        
        # Determine overall status
        overall_status = "ok" if config_valid and firestore_status["connected"] and gemini_status["connected"] else "degraded"
        
        checks = {
            "configuration": "ok" if config_valid else "error",
            "firestore": "ok" if firestore_status["connected"] else "error",
            "gemini": "ok" if gemini_status["connected"] else "error"
        }
        
        response = ResponseFormatter.format_health_response(
            status=overall_status,
            message="Service is running",
            service="firestore-gemini-api",
            version="1.0.0",
            checks=checks
        )
        
        return HealthResponse(**response)
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        
        error_response = ResponseFormatter.format_health_response(
            status="error",
            message=f"Health check failed: {str(e)}",
            service="firestore-gemini-api",
            version="1.0.0"
        )
        
        return HealthResponse(**error_response)


@router.get("/collections/{collection_name}/info")
async def get_collection_info(collection_name: str) -> Dict[str, Any]:
    """
    Get information about a specific Firestore collection.
    
    Args:
        collection_name: Name of the collection
    
    Returns:
        Dictionary with collection information
    
    Raises:
        HTTPException: If collection info cannot be retrieved
    """
    try:
        info = firestore_service.get_collection_info(collection_name)
        return info
        
    except ValidationError as e:
        logger.warning(f"Collection info validation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": str(e)}
        )
        
    except Exception as e:
        logger.error(f"Failed to get collection info: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to get collection information"}
        )


@router.get("/collections")
async def list_collections() -> Dict[str, Any]:
    """
    List available Firestore collections.
    
    Returns:
        Dictionary with available collections
    """
    try:
        firestore_status = firestore_service.test_connection()
        
        if not firestore_status["connected"]:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail={"error": "Firestore connection not available"}
            )
        
        return {
            "collections": firestore_status.get("collections", []),
            "total_count": firestore_status.get("collections_count", 0)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to list collections: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to list collections"}
        )


@router.get("/document/{collection_name}/{document_id}")
async def get_document(collection_name: str, document_id: str) -> Dict[str, Any]:
    """
    Get a specific document by ID from a collection.
    
    Args:
        collection_name: Name of the collection
        document_id: ID of the document
    
    Returns:
        Document data
    
    Raises:
        HTTPException: If document cannot be retrieved
    """
    try:
        document = firestore_service.get_document_by_id(collection_name, document_id)
        
        if document is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": f"Document {document_id} not found in collection {collection_name}"}
            )
        
        return document
        
    except HTTPException:
        raise
    except ValidationError as e:
        logger.warning(f"Document retrieval validation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": str(e)}
        )
        
    except Exception as e:
        logger.error(f"Failed to get document: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to retrieve document"}
        )


