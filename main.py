"""
FastAPI Backend Server - Complete Working Version
Handles all API requests for misinformation detection
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import uvicorn
import logging
import sys
import os
from datetime import datetime

# Add backend to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import configurations and modules
from config import config
from workflow.langgraph_workflow import MisinformationWorkflow
from database.mongodb_client import MongoDBClient

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Misinformation Detection API",
    description="AI-powered system to detect fake news, scams, and deepfakes in India",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for all unhandled errors"""
    logger.error(f"Global exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": f"Internal server error: {str(exc)}",
            "status": "error",
            "message": "Please try again later"
        }
    )

# Request/Response Models
class TextAnalysisRequest(BaseModel):
    text: str
    source: Optional[str] = None

class AnalysisResponse(BaseModel):
    credibility_score: int
    is_fake: bool
    is_scam: bool
    confidence_score: float
    explanation: Dict[str, Any]
    recommendations: List[str]
    analysis_id: Optional[str] = None
    timestamp: Optional[str] = None

# Initialize components
db_client = MongoDBClient()
workflow = MisinformationWorkflow()

# ==================== HEALTH CHECK ENDPOINTS ====================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Misinformation Detection API is running",
        "version": "1.0.0",
        "status": "active",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "backend": "running",
        "database": "connected" if db_client.connected else "memory_mode",
        "timestamp": datetime.now().isoformat()
    }

# ==================== TEXT ANALYSIS ENDPOINTS ====================

@app.post("/api/v1/analyze/text", response_model=AnalysisResponse)
async def analyze_text(request: TextAnalysisRequest):
    """
    Analyze text content for misinformation and scams
    
    Args:
        request: TextAnalysisRequest containing text and optional source
        
    Returns:
        AnalysisResponse with credibility score and details
    """
    try:
        # Validate input
        if not request.text or len(request.text.strip()) == 0:
            raise HTTPException(status_code=400, detail="Text content cannot be empty")
        
        if len(request.text) > 10000:
            raise HTTPException(status_code=400, detail="Text too long (max 10000 characters)")
        
        logger.info(f"📝 Analyzing text from {request.source or 'unknown'} (length: {len(request.text)})")
        logger.info(f"Text preview: {request.text[:100]}...")
        
        # Process through workflow
        result = await workflow.process_text(request.text, request.source)
        
        # Ensure all required fields exist
        result = ensure_result_fields(result)
        
        # Add metadata
        result["analysis_id"] = f"analysis_{datetime.now().timestamp()}"
        result["timestamp"] = datetime.now().isoformat()
        result["content_type"] = "text"
        result["source"] = request.source
        
        # Save to database (async, don't wait for result)
        try:
            await db_client.save_analysis_result(result)
            logger.info(f"✅ Analysis saved: {result['analysis_id']}")
        except Exception as e:
            logger.warning(f"Could not save to database: {e}")
        
        logger.info(f"✅ Analysis complete. Credibility: {result['credibility_score']}/100")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Text analysis error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

# ==================== IMAGE ANALYSIS ENDPOINTS ====================

@app.post("/api/v1/analyze/image")
async def analyze_image(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    """
    Analyze image for deepfake detection
    
    Args:
        file: Uploaded image file
        
    Returns:
        Analysis results with deepfake detection
    """
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Check file type
        allowed_types = ['image/jpeg', 'image/png', 'image/jpg', 'image/gif', 'image/bmp']
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid file type. Allowed: {', '.join(allowed_types)}"
            )
        
        logger.info(f"🖼️ Analyzing image: {file.filename} ({file.content_type})")
        
        # Read image file
        image_data = await file.read()
        
        # Check file size (max 10MB)
        if len(image_data) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Image too large (max 10MB)")
        
        # Analyze image
        from models.image_model import ImageAnalyzer
        image_analyzer = ImageAnalyzer()
        result = await image_analyzer.detect_deepfake(image_data)
        
        # Ensure required fields
        result = ensure_image_result_fields(result)
        
        # Add metadata
        result["analysis_id"] = f"image_{datetime.now().timestamp()}"
        result["timestamp"] = datetime.now().isoformat()
        result["filename"] = file.filename
        
        # Save to database in background
        if background_tasks:
            background_tasks.add_task(db_client.save_analysis_result, result)
        
        logger.info(f"✅ Image analysis complete. Deepfake: {result.get('is_deepfake', False)}")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Image analysis error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Image analysis failed: {str(e)}")

# ==================== VIDEO ANALYSIS ENDPOINTS ====================

@app.post("/api/v1/analyze/video")
async def analyze_video(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    """
    Analyze video for deepfake detection
    
    Args:
        file: Uploaded video file
        
    Returns:
        Analysis results with deepfake detection
    """
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Check file type
        allowed_types = ['video/mp4', 'video/avi', 'video/mov', 'video/mkv']
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {', '.join(allowed_types)}"
            )
        
        logger.info(f"🎥 Analyzing video: {file.filename} ({file.content_type})")
        
        # Read video file
        video_data = await file.read()
        
        # Check file size (max 50MB)
        if len(video_data) > 50 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Video too large (max 50MB)")
        
        # Analyze video
        from models.video_model import VideoAnalyzer
        video_analyzer = VideoAnalyzer()
        result = await video_analyzer.analyze_video(video_data)
        
        # Ensure required fields
        result = ensure_video_result_fields(result)
        
        # Add metadata
        result["analysis_id"] = f"video_{datetime.now().timestamp()}"
        result["timestamp"] = datetime.now().isoformat()
        result["filename"] = file.filename
        
        # Save to database
        if background_tasks:
            background_tasks.add_task(db_client.save_analysis_result, result)
        
        logger.info(f"✅ Video analysis complete. Deepfake: {result.get('is_deepfake', False)}")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Video analysis error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Video analysis failed: {str(e)}")

# ==================== STATISTICS ENDPOINTS ====================

@app.get("/api/v1/stats/daily")
async def get_daily_stats():
    """
    Get daily analysis statistics
    """
    try:
        stats = await db_client.get_daily_stats()
        return {
            "status": "success",
            "data": stats,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Stats error: {str(e)}")
        return {
            "status": "error",
            "message": "Could not fetch statistics",
            "data": {
                "total_analyses": 0,
                "fake_count": 0,
                "scam_count": 0,
                "avg_credibility": 50
            }
        }

@app.get("/api/v1/stats/recent")
async def get_recent_analyses(limit: int = 10):
    """
    Get recent analyses
    """
    try:
        analyses = await db_client.get_recent_analyses(limit)
        return {
            "status": "success",
            "data": analyses,
            "count": len(analyses)
        }
    except Exception as e:
        logger.error(f"Recent analyses error: {str(e)}")
        return {
            "status": "error",
            "data": [],
            "count": 0
        }

# ==================== TEST ENDPOINTS ====================

@app.post("/api/v1/test")
async def test_endpoint():
    """
    Simple test endpoint to verify API is working
    """
    return {
        "status": "success",
        "message": "API is working",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/test/text")
async def test_text_analysis(request: TextAnalysisRequest):
    """
    Test endpoint for text analysis (returns sample response)
    """
    return {
        "credibility_score": 75,
        "is_fake": False,
        "is_scam": False,
        "confidence_score": 0.75,
        "explanation": {
            "summary": "Test response - Backend is working!",
            "detailed": "This is a test response to verify API connectivity."
        },
        "recommendations": ["Test recommendation 1", "Test recommendation 2"],
        "test_mode": True
    }

# ==================== HELPER FUNCTIONS ====================

def ensure_result_fields(result: Dict) -> Dict:
    """Ensure all required fields exist in result"""
    required_fields = {
        "credibility_score": 50,
        "is_fake": False,
        "is_scam": False,
        "confidence_score": 0.5,
        "explanation": {"summary": "Analysis completed", "detailed": "No detailed explanation available"},
        "recommendations": ["Verify content from trusted sources"]
    }
    
    for field, default_value in required_fields.items():
        if field not in result or result[field] is None:
            result[field] = default_value
    
    # Ensure explanation has required fields
    if isinstance(result["explanation"], dict):
        if "summary" not in result["explanation"]:
            result["explanation"]["summary"] = "Analysis completed"
        if "detailed" not in result["explanation"]:
            result["explanation"]["detailed"] = "No detailed explanation available"
        if "manipulation_techniques" not in result["explanation"]:
            result["explanation"]["manipulation_techniques"] = []
    else:
        result["explanation"] = {
            "summary": str(result["explanation"]),
            "detailed": "Analysis completed",
            "manipulation_techniques": []
        }
    
    return result

def ensure_image_result_fields(result: Dict) -> Dict:
    """Ensure all required fields exist in image result"""
    default_result = {
        "is_fake": False,
        "is_deepfake": False,
        "confidence_score": 0.5,
        "credibility_score": 50,
        "explanation": "Image analysis completed",
        "manipulation_techniques": []
    }
    
    for field, default_value in default_result.items():
        if field not in result:
            result[field] = default_value
    
    return result

def ensure_video_result_fields(result: Dict) -> Dict:
    """Ensure all required fields exist in video result"""
    default_result = {
        "is_fake": False,
        "is_deepfake": False,
        "confidence_score": 0.5,
        "credibility_score": 50,
        "explanation": "Video analysis completed",
        "total_frames_analyzed": 0
    }
    
    for field, default_value in default_result.items():
        if field not in result:
            result[field] = default_value
    
    return result

# ==================== ERROR HANDLERS ====================

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "status": "error",
            "status_code": exc.status_code
        }
    )

@app.exception_handler(500)
async def internal_server_error_handler(request: Request, exc: Exception):
    """Handle 500 internal server errors"""
    logger.error(f"Internal server error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error. Please try again later.",
            "status": "error",
            "status_code": 500
        }
    )

# ==================== MIDDLEWARE ====================

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests"""
    start_time = datetime.now()
    
    # Log request
    logger.info(f"➡️ {request.method} {request.url.path}")
    
    # Process request
    response = await call_next(request)
    
    # Log response
    duration = (datetime.now() - start_time).total_seconds()
    logger.info(f"⬅️ {request.method} {request.url.path} - {response.status_code} ({duration:.2f}s)")
    
    return response

# ==================== STARTUP & SHUTDOWN ====================

@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    logger.info("🚀 Starting Misinformation Detection API...")
    logger.info(f"📊 Database: {'MongoDB' if db_client.connected else 'In-Memory Storage'}")
    logger.info(f"🔧 Workflow: Initialized")
    logger.info("✅ API is ready to accept requests")

@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    logger.info("🛑 Shutting down Misinformation Detection API...")
    if db_client.client:
        db_client.client.close()
        logger.info("📊 Database connection closed")

# ==================== MAIN ENTRY POINT ====================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )