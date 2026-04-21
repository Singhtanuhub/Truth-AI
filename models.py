"""
Database Models/Schemas for MongoDB
Defines data structures for storing analysis results
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum

# Define enums for consistent data types
class ContentType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    URL = "url"

class CredibilityLevel(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"

class AnalysisStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class ScamType(str, Enum):
    KYC_SCAM = "KYC Scam"
    LOTTERY_SCAM = "Lottery Scam"
    JOB_SCAM = "Job Scam"
    INVESTMENT_SCAM = "Investment Scam"
    IMPERSONATION = "Impersonation"
    PHISHING = "Phishing"
    OTHER = "Other"

# Analysis Result Model
class AnalysisResult:
    """
    Schema for storing analysis results in MongoDB
    """
    
    @staticmethod
    def get_schema() -> Dict:
        """
        Returns the MongoDB schema definition
        """
        return {
            "validator": {
                "$jsonSchema": {
                    "bsonType": "object",
                    "required": ["analysis_id", "content_type", "timestamp", "credibility_score"],
                    "properties": {
                        "analysis_id": {
                            "bsonType": "string",
                            "description": "Unique identifier for the analysis"
                        },
                        "content_type": {
                            "enum": ["text", "image", "video", "url"],
                            "description": "Type of content analyzed"
                        },
                        "timestamp": {
                            "bsonType": "string",
                            "description": "ISO format timestamp of analysis"
                        },
                        "credibility_score": {
                            "bsonType": "int",
                            "minimum": 0,
                            "maximum": 100,
                            "description": "Credibility score (0-100)"
                        },
                        "credibility_level": {
                            "enum": ["High", "Medium", "Low"],
                            "description": "Credibility level classification"
                        },
                        "is_fake": {
                            "bsonType": "bool",
                            "description": "Whether content is detected as fake"
                        },
                        "is_scam": {
                            "bsonType": "bool",
                            "description": "Whether content is detected as scam"
                        },
                        "confidence_score": {
                            "bsonType": "double",
                            "minimum": 0,
                            "maximum": 1,
                            "description": "Model confidence score"
                        },
                        "source": {
                            "bsonType": "string",
                            "description": "Source of the content (WhatsApp, Facebook, etc.)"
                        },
                        "user_id": {
                            "bsonType": "string",
                            "description": "Optional user identifier"
                        },
                        "classification_result": {
                            "bsonType": "object",
                            "description": "Detailed classification results"
                        },
                        "scam_detection_result": {
                            "bsonType": "object",
                            "description": "Scam detection results"
                        },
                        "fact_check_result": {
                            "bsonType": "array",
                            "description": "Fact-check API results"
                        },
                        "explanation": {
                            "bsonType": "object",
                            "description": "Generated explanation"
                        },
                        "manipulation_techniques": {
                            "bsonType": "array",
                            "description": "Detected manipulation techniques"
                        },
                        "recommendations": {
                            "bsonType": "array",
                            "description": "User recommendations"
                        },
                        "processing_time_ms": {
                            "bsonType": "int",
                            "description": "Processing time in milliseconds"
                        },
                        "status": {
                            "enum": ["pending", "processing", "completed", "failed"],
                            "description": "Analysis status"
                        },
                        "error_message": {
                            "bsonType": "string",
                            "description": "Error message if analysis failed"
                        },
                        "metadata": {
                            "bsonType": "object",
                            "description": "Additional metadata"
                        }
                    }
                }
            }
        }
    
    @staticmethod
    def create_indexes(collection):
        """
        Create indexes for efficient querying
        """
        # Index for timestamp queries
        collection.create_index([("timestamp", -1)])
        
        # Index for credibility score range queries
        collection.create_index([("credibility_score", -1)])
        
        # Compound index for filtering by date and credibility
        collection.create_index([("timestamp", -1), ("credibility_score", -1)])
        
        # Index for content type filtering
        collection.create_index([("content_type", 1)])
        
        # Index for scam detection
        collection.create_index([("is_scam", 1), ("timestamp", -1)])
        
        # Index for fake news detection
        collection.create_index([("is_fake", 1), ("timestamp", -1)])
        
        # Text index for searching content
        collection.create_index([
            ("classification_result.original_text", "text"),
            ("explanation.summary", "text")
        ])
        
        # TTL index to auto-delete old data after 90 days
        collection.create_index([("timestamp", 1)], expireAfterSeconds=7776000)

# Request/Response Models for API
class AnalysisRequest:
    """
    Model for analysis request
    """
    def __init__(self, content: str, content_type: str = "text", 
                 source: Optional[str] = None, user_id: Optional[str] = None):
        self.content = content
        self.content_type = content_type
        self.source = source
        self.user_id = user_id
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "content": self.content,
            "content_type": self.content_type,
            "source": self.source,
            "user_id": self.user_id,
            "timestamp": self.timestamp
        }

class AnalysisResponse:
    """
    Model for analysis response
    """
    def __init__(self, analysis_id: str, credibility_score: int, 
                 credibility_level: str, is_fake: bool, is_scam: bool,
                 explanation: Dict, recommendations: List[str]):
        self.analysis_id = analysis_id
        self.credibility_score = credibility_score
        self.credibility_level = credibility_level
        self.is_fake = is_fake
        self.is_scam = is_scam
        self.explanation = explanation
        self.recommendations = recommendations
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON response"""
        return {
            "analysis_id": self.analysis_id,
            "credibility_score": self.credibility_score,
            "credibility_level": self.credibility_level,
            "is_fake": self.is_fake,
            "is_scam": self.is_scam,
            "explanation": self.explanation,
            "recommendations": self.recommendations,
            "timestamp": self.timestamp
        }

class FactCheckResult:
    """
    Model for fact-check results
    """
    def __init__(self, claim: str, rating: str, source: str, 
                 explanation: str, url: Optional[str] = None):
        self.claim = claim
        self.rating = rating
        self.source = source
        self.explanation = explanation
        self.url = url
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "claim": self.claim,
            "rating": self.rating,
            "source": self.source,
            "explanation": self.explanation,
            "url": self.url,
            "timestamp": self.timestamp
        }

class UserFeedback:
    """
    Model for user feedback on analysis results
    """
    def __init__(self, analysis_id: str, user_id: str, 
                 feedback_type: str, comments: Optional[str] = None):
        self.analysis_id = analysis_id
        self.user_id = user_id
        self.feedback_type = feedback_type  # "correct", "incorrect", "unsure"
        self.comments = comments
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "analysis_id": self.analysis_id,
            "user_id": self.user_id,
            "feedback_type": self.feedback_type,
            "comments": self.comments,
            "timestamp": self.timestamp
        }

class DailyStats:
    """
    Model for daily statistics
    """
    def __init__(self, date: str):
        self.date = date
        self.total_analyses = 0
        self.fake_count = 0
        self.scam_count = 0
        self.deepfake_count = 0
        self.avg_credibility_score = 0
        self.top_scam_types = []
        self.top_manipulation_techniques = []
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "date": self.date,
            "total_analyses": self.total_analyses,
            "fake_count": self.fake_count,
            "scam_count": self.scam_count,
            "deepfake_count": self.deepfake_count,
            "avg_credibility_score": self.avg_credibility_score,
            "top_scam_types": self.top_scam_types,
            "top_manipulation_techniques": self.top_manipulation_techniques
        }

# Helper function to create analysis document
def create_analysis_document(analysis_id: str, content_type: str, 
                             result: Dict, processing_time_ms: int) -> Dict:
    """
    Create a MongoDB document from analysis results
    """
    return {
        "analysis_id": analysis_id,
        "content_type": content_type,
        "timestamp": datetime.now().isoformat(),
        "credibility_score": result.get("credibility_score", 50),
        "credibility_level": result.get("credibility_level", "Medium"),
        "is_fake": result.get("is_fake", False),
        "is_scam": result.get("is_scam", False),
        "confidence_score": result.get("confidence_score", 0.5),
        "source": result.get("source"),
        "user_id": result.get("user_id"),
        "classification_result": result.get("classification_result", {}),
        "scam_detection_result": result.get("scam_detection_result", {}),
        "fact_check_result": result.get("fact_checks", []),
        "explanation": result.get("explanation", {}),
        "manipulation_techniques": result.get("explanation", {}).get("manipulation_techniques", []),
        "recommendations": result.get("recommendations", []),
        "processing_time_ms": processing_time_ms,
        "status": "completed",
        "metadata": {
            "model_version": "1.0",
            "workflow_version": "langgraph_v1"
        }
    }

# Validation functions
def validate_analysis_request(data: Dict) -> tuple:
    """
    Validate analysis request data
    Returns (is_valid, error_message)
    """
    if not data.get("content"):
        return False, "Content is required"
    
    content_type = data.get("content_type", "text")
    if content_type not in ["text", "image", "video", "url"]:
        return False, f"Invalid content_type: {content_type}. Must be one of: text, image, video, url"
    
    if content_type == "text" and len(data["content"]) > 10000:
        return False, "Text content exceeds maximum length of 10000 characters"
    
    return True, None

def validate_feedback(data: Dict) -> tuple:
    """
    Validate user feedback data
    Returns (is_valid, error_message)
    """
    if not data.get("analysis_id"):
        return False, "analysis_id is required"
    
    if not data.get("feedback_type"):
        return False, "feedback_type is required"
    
    feedback_type = data["feedback_type"]
    if feedback_type not in ["correct", "incorrect", "unsure"]:
        return False, f"Invalid feedback_type: {feedback_type}"
    
    return True, None

# Aggregation pipelines for statistics
def get_daily_stats_pipeline(date: str) -> List[Dict]:
    """
    MongoDB aggregation pipeline for daily statistics
    """
    return [
        {
            "$match": {
                "timestamp": {
                    "$gte": f"{date}T00:00:00",
                    "$lte": f"{date}T23:59:59"
                }
            }
        },
        {
            "$group": {
                "_id": None,
                "total": {"$sum": 1},
                "fake_count": {"$sum": {"$cond": ["$is_fake", 1, 0]}},
                "scam_count": {"$sum": {"$cond": ["$is_scam", 1, 0]}},
                "avg_credibility": {"$avg": "$credibility_score"}
            }
        }
    ]

def get_trends_pipeline(days: int = 7) -> List[Dict]:
    """
    MongoDB aggregation pipeline for trend analysis
    """
    from datetime import datetime, timedelta
    
    start_date = (datetime.now() - timedelta(days=days)).isoformat()
    
    return [
        {
            "$match": {
                "timestamp": {"$gte": start_date}
            }
        },
        {
            "$group": {
                "_id": {
                    "$dateToString": {
                        "format": "%Y-%m-%d",
                        "date": {"$dateFromString": {"dateString": "$timestamp"}}
                    }
                },
                "count": {"$sum": 1},
                "avg_credibility": {"$avg": "$credibility_score"},
                "fake_ratio": {
                    "$avg": {"$cond": ["$is_fake", 1, 0]}
                }
            }
        },
        {
            "$sort": {"_id": 1}
        }
    ]

# Export all models
__all__ = [
    'ContentType',
    'CredibilityLevel', 
    'AnalysisStatus',
    'ScamType',
    'AnalysisResult',
    'AnalysisRequest',
    'AnalysisResponse',
    'FactCheckResult',
    'UserFeedback',
    'DailyStats',
    'create_analysis_document',
    'validate_analysis_request',
    'validate_feedback',
    'get_daily_stats_pipeline',
    'get_trends_pipeline'
]