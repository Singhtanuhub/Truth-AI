"""
Workflow Nodes - Individual processing steps
"""

from typing import Dict, Any, List, Optional
import logging
from datetime import datetime
import re
from PIL import Image
import io

from models.text_model import TextAnalyzer
from models.image_model import ImageAnalyzer
from models.video_model import VideoAnalyzer
from models.scam_detector import ScamDetector

# Don't import FactCheckAPI directly here - use lazy import
# from api.fact_check_api import FactCheckAPI

from utils.explanation import ExplanationGenerator
from utils.credibility import CredibilityCalculator

logger = logging.getLogger(__name__)


class WorkflowNodes:
    """
    Collection of node functions for LangGraph workflow
    """
    
    def __init__(self):
        self.text_analyzer = TextAnalyzer()
        self.image_analyzer = ImageAnalyzer()
        self.video_analyzer = VideoAnalyzer()
        self.scam_detector = ScamDetector()
        self._fact_checker = None  # Lazy initialization
        self.explanation_gen = ExplanationGenerator()
        self.credibility_calc = CredibilityCalculator()
    
    @property
    def fact_checker(self):
        """Lazy import to avoid circular dependency"""
        if self._fact_checker is None:
            from api.fact_check_api import FactCheckAPI
            self._fact_checker = FactCheckAPI()
        return self._fact_checker
    
    async def preprocess_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Preprocess input content"""
        logger.info("📝 Preprocessing content...")
        
        try:
            content_type = state.get("content_type", "text")
            raw_content = state.get("raw_content")
            
            if content_type == "text":
                text = raw_content if isinstance(raw_content, str) else str(raw_content)
                text = re.sub(r'\s+', ' ', text)
                text = re.sub(r'[^\w\s.,!?;:]', '', text)
                text = text.lower().strip()
                state["preprocessed_content"] = text
                
            elif content_type == "image":
                if isinstance(raw_content, bytes):
                    image = Image.open(io.BytesIO(raw_content))
                else:
                    image = raw_content
                image = image.resize((224, 224))
                if image.mode != 'RGB':
                    image = image.convert('RGB')
                state["preprocessed_content"] = image
                
            elif content_type == "video":
                state["preprocessed_content"] = raw_content
                
            state["timestamp"] = datetime.now().isoformat()
            state["preprocessing_status"] = "completed"
            
        except Exception as e:
            logger.error(f"Preprocessing failed: {str(e)}")
            state["error"] = f"Preprocessing error: {str(e)}"
            state["preprocessing_status"] = "failed"
        
        return state
    
    async def classify_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Classify content using AI models"""
        logger.info("🤖 Classifying content...")
        
        try:
            content_type = state.get("content_type")
            preprocessed = state.get("preprocessed_content")
            
            if content_type == "text":
                result = await self.text_analyzer.analyze(preprocessed)
            elif content_type == "image":
                if hasattr(preprocessed, 'tobytes'):
                    img_bytes = io.BytesIO()
                    preprocessed.save(img_bytes, format='PNG')
                    img_bytes = img_bytes.getvalue()
                else:
                    img_bytes = preprocessed
                result = await self.image_analyzer.detect_deepfake(img_bytes)
            elif content_type == "video":
                result = await self.video_analyzer.analyze_video(preprocessed)
            else:
                result = {"is_fake": False, "confidence": 0.5}
            
            state["classification_result"] = result
            state["classification_status"] = "completed"
            
        except Exception as e:
            logger.error(f"Classification failed: {str(e)}")
            state["error"] = f"Classification error: {str(e)}"
            state["classification_status"] = "failed"
        
        return state
    
    async def detect_scam_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Detect scams and phishing attempts"""
        logger.info("🕵️ Detecting scams...")
        
        try:
            content_type = state.get("content_type")
            
            if content_type == "text":
                text_content = state.get("preprocessed_content")
                scam_result = await self.scam_detector.detect(text_content)
            else:
                scam_result = {"is_scam": False, "confidence": 0.0}
            
            state["scam_detection_result"] = scam_result
            state["scam_detection_status"] = "completed"
            
        except Exception as e:
            logger.error(f"Scam detection failed: {str(e)}")
            state["error"] = f"Scam detection error: {str(e)}"
            state["scam_detection_status"] = "failed"
        
        return state
    
    async def fact_check_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Verify claims using fact-check APIs"""
        logger.info("🔍 Fact-checking claims...")
        
        try:
            content_type = state.get("content_type")
            
            if content_type == "text":
                text_content = state.get("preprocessed_content")
                claims = self._extract_claims_for_fact_check(text_content)
                
                fact_checks = []
                for claim in claims[:3]:
                    result = await self.fact_checker.check_claim(claim)
                    if result:
                        fact_checks.append(result)
                
                state["fact_check_result"] = fact_checks
            else:
                state["fact_check_result"] = []
            
            state["fact_check_status"] = "completed"
            
        except Exception as e:
            logger.error(f"Fact-check failed: {str(e)}")
            state["error"] = f"Fact-check error: {str(e)}"
            state["fact_check_status"] = "failed"
        
        return state
    
    def _extract_claims_for_fact_check(self, text: str) -> List[str]:
        """Extract potential claims for fact-checking"""
        sentences = re.split(r'[.!?]+', text)
        claim_indicators = ['according to', 'report', 'study', 'research', 'claimed', 'said', 'stated']
        
        claims = []
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence.split()) > 5:
                if any(indicator in sentence.lower() for indicator in claim_indicators):
                    claims.append(sentence)
                elif re.search(r'\d+', sentence):
                    claims.append(sentence)
        
        return claims
    
    async def explain_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate human-readable explanation"""
        logger.info("📖 Generating explanation...")
        
        try:
            explanation = await self.explanation_gen.generate(
                classification=state.get("classification_result", {}),
                scam_result=state.get("scam_detection_result", {}),
                fact_checks=state.get("fact_check_result", [])
            )
            
            state["explanation"] = explanation
            state["explanation_status"] = "completed"
            
        except Exception as e:
            logger.error(f"Explanation generation failed: {str(e)}")
            state["error"] = f"Explanation error: {str(e)}"
            state["explanation_status"] = "failed"
        
        return state
    
    async def credibility_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate final credibility score"""
        logger.info("📊 Calculating credibility score...")
        
        try:
            final_result = await self.credibility_calc.calculate(
                classification=state.get("classification_result", {}),
                scam_detection=state.get("scam_detection_result", {}),
                fact_checks=state.get("fact_check_result", []),
                explanation=state.get("explanation", {})
            )
            
            final_result["analysis_id"] = state.get("content_id")
            final_result["timestamp"] = state.get("timestamp")
            final_result["content_type"] = state.get("content_type")
            
            state["final_result"] = final_result
            state["credibility_status"] = "completed"
            
        except Exception as e:
            logger.error(f"Credibility calculation failed: {str(e)}")
            state["error"] = f"Credibility error: {str(e)}"
            state["credibility_status"] = "failed"
        
        return state
    
    async def moderation_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Moderate content before analysis"""
        logger.info("🛡️ Moderating content...")
        
        try:
            content = state.get("raw_content", "")
            
            moderation_result = {
                "is_allowed": True,
                "blocked_reasons": [],
                "action": "allow"
            }
            
            if isinstance(content, str):
                blocked_words = ['hate', 'violence', 'abuse']
                for word in blocked_words:
                    if word in content.lower():
                        moderation_result["is_allowed"] = False
                        moderation_result["blocked_reasons"].append(f"Contains: {word}")
                        moderation_result["action"] = "block"
                        break
            
            state["moderation_result"] = moderation_result
            
            if moderation_result["action"] == "block":
                state["error"] = "Content blocked: " + ", ".join(moderation_result["blocked_reasons"])
                state["final_result"] = {
                    "credibility_score": 0,
                    "is_fake": True,
                    "is_scam": False,
                    "explanation": {"summary": "Content blocked by moderation"}
                }
            
        except Exception as e:
            logger.error(f"Moderation error: {str(e)}")
            state["moderation_result"] = {"is_allowed": True, "action": "allow"}
        
        return state
    
    async def error_handler_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Handle errors and provide fallback responses"""
        logger.warning("⚠️ Error handler activated")
        
        error_msg = state.get("error", "Unknown error occurred")
        
        fallback_result = {
            "is_fake": False,
            "confidence_score": 0.5,
            "credibility_score": 50,
            "error": error_msg,
            "explanation": {
                "summary": "Analysis could not be completed due to a technical error.",
                "detailed": error_msg
            },
            "recommendations": [
                "Please try again later",
                "Check your internet connection",
                "Verify content from trusted sources manually"
            ]
        }
        
        state["final_result"] = fallback_result
        return state