"""
Configuration module for Firebase Firestore and Gemini API.
Handles initialization and credential management.
"""
import os
from typing import Optional
from google.cloud import firestore
import google.generativeai as genai
from app.utils.logger import setup_logger

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

logger = setup_logger(__name__)


class Config:
    """Configuration class for managing Firebase and Gemini settings."""
    
    # Firebase Configuration
    FIREBASE_PROJECT_ID: str = os.getenv("FIREBASE_PROJECT_ID", "")
    FIREBASE_CREDENTIALS_PATH: str = os.getenv("FIREBASE_CREDENTIALS_PATH", "")
    FIRESTORE_COLLECTION: str = os.getenv("FIRESTORE_COLLECTION", "users")
    
    # Gemini Configuration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    
    # Query Configuration
    MAX_QUERY_RESULTS: int = int(os.getenv("MAX_QUERY_RESULTS", "100"))
    
    # Whitelisted fields for Firestore queries
    ALLOWED_FIELDS = [
        "name",
        "email",
        "age",
        "phone",
        "phoneNumber",
        "registerNumber",
        "rollNumber",
        "department",
        "college",
        "year",
        "role",
        "displayName",
        "stats.leetcode.solved",
        "stats.leetcode.totalSolved",
        "stats.leetcode.easySolved",
        "stats.leetcode.mediumSolved",
        "stats.leetcode.hardSolved",
        "stats.leetcode.contests",
        "stats.github.repos",
        "stats.github.stars",
        "stats.github.contributions",
        "stats.codeforces.rating",
        "stats.codeforces.rank",
        "stats.codeforces.problemsSolved",
        "stats.atcoder.rating",
        "stats.atcoder.problemsSolved",
        "stats.hackerrank.problemsSolved",
        "platformData.leetcode.totalSolved",
        "platformData.github.repositories",
        "platformData.github.totalStars",
        "platformData.codeforces.rating",
        "platformData.atcoder.rating",
        "location",
        "skills",
        "experience_years",
        "created_at",
        "updated_at",
        "createdAt",
        "updatedAt"
    ]
    
    # Allowed Firestore operators
    ALLOWED_OPERATORS = ["==", ">", "<", ">=", "<=", "!=", "in", "not-in", "array-contains"]
    
    _firestore_client: Optional[firestore.Client] = None
    _gemini_model = None
    
    @classmethod
    def get_firestore_client(cls) -> firestore.Client:
        """Initialize and return Firestore client (singleton pattern)."""
        if cls._firestore_client is None:
            try:
                # Get absolute path to credentials file
                creds_path = os.path.abspath(cls.FIREBASE_CREDENTIALS_PATH)
                logger.info(f"Looking for credentials at: {creds_path}")
                
                if cls.FIREBASE_CREDENTIALS_PATH and os.path.exists(creds_path):
                    logger.info(f"Using service account file: {creds_path}")
                    cls._firestore_client = firestore.Client.from_service_account_json(
                        creds_path
                    )
                    logger.info("Firestore client initialized with service account")
                else:
                    logger.warning(f"Service account file not found at: {creds_path}")
                    logger.warning("Falling back to default credentials")
                    # Use application default credentials
                    cls._firestore_client = firestore.Client(project=cls.FIREBASE_PROJECT_ID)
                    logger.info("Firestore client initialized with default credentials")
            except Exception as e:
                logger.error(f"Failed to initialize Firestore client: {str(e)}")
                raise
        return cls._firestore_client
    
    @classmethod
    def get_gemini_model(cls):
        """Initialize and return Gemini model (singleton pattern)."""
        if cls._gemini_model is None:
            try:
                genai.configure(api_key=cls.GEMINI_API_KEY)
                cls._gemini_model = genai.GenerativeModel(cls.GEMINI_MODEL)
                logger.info(f"Gemini model initialized: {cls.GEMINI_MODEL}")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini model: {str(e)}")
                raise
        return cls._gemini_model
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate that all required configuration is present."""
        errors = []
        
        if not cls.GEMINI_API_KEY:
            errors.append("GEMINI_API_KEY is not set")
        
        if not cls.FIREBASE_PROJECT_ID:
            errors.append("FIREBASE_PROJECT_ID is not set")
        
        if errors:
            logger.error(f"Configuration validation failed: {', '.join(errors)}")
            return False
        
        logger.info("Configuration validation passed")
        return True


# Initialize configuration on module import
config = Config()