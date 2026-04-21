"""
Credibility Score Calculator
Computes overall trustworthiness score (0-100)
"""

import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

class CredibilityCalculator:
    """
    Calculates credibility score based on multiple factors
    Score range: 0 (completely fake) to 100 (completely credible)
    """
    
    def __init__(self):
        # Weights for different factors
        self.weights = {
            "classification": 0.35,
            "scam_detection": 0.25,
            "fact_checks": 0.25,
            "source_quality": 0.10,
            "language_patterns": 0.05
        }
        
    async def calculate(self, classification: Dict, scam_detection: Dict,
                       fact_checks: List, explanation: Dict) -> Dict:
        """
        Calculate overall credibility score
        """
        try:
            scores = {}
            
            # 1. Classification score
            if classification:
                if classification.get("is_fake", False):
                    scores["classification"] = (1 - classification.get("confidence", 0.5)) * 100
                else:
                    scores["classification"] = classification.get("confidence", 0.5) * 100
            else:
                scores["classification"] = 50
            
            # 2. Scam detection score
            if scam_detection:
                if scam_detection.get("is_scam", False):
                    scores["scam_detection"] = (1 - scam_detection.get("confidence", 0.5)) * 100
                else:
                    scores["scam_detection"] = scam_detection.get("confidence", 0.5) * 100
            else:
                scores["scam_detection"] = 50
            
            # 3. Fact check score
            if fact_checks:
                # Calculate based on fact check ratings
                total_rating = 0
                for fc in fact_checks:
                    rating = fc.get("rating", "")
                    if "true" in rating.lower():
                        total_rating += 100
                    elif "false" in rating.lower():
                        total_rating += 0
                    elif "misleading" in rating.lower():
                        total_rating += 30
                    else:
                        total_rating += 50
                scores["fact_checks"] = total_rating / len(fact_checks)
            else:
                scores["fact_checks"] = 50  # Neutral when no fact checks
            
            # 4. Source quality (simplified - can be enhanced)
            scores["source_quality"] = 60  # Default medium quality
            
            # 5. Language patterns
            scores["language_patterns"] = self._analyze_language_quality(classification)
            
            # Calculate weighted score
            credibility_score = 0
            for factor, weight in self.weights.items():
                credibility_score += scores.get(factor, 50) * weight
            
            # Round to integer
            credibility_score = int(round(credibility_score))
            
            # Determine credibility level
            if credibility_score >= 70:
                level = "High"
                color = "green"
                icon = "✅"
            elif credibility_score >= 40:
                level = "Medium"
                color = "yellow"
                icon = "⚠️"
            else:
                level = "Low"
                color = "red"
                icon = "🚨"
            
            # Generate final result
            result = {
                "credibility_score": credibility_score,
                "credibility_level": level,
                "credibility_color": color,
                "credibility_icon": icon,
                "is_fake": credibility_score < 50,
                "is_scam": scam_detection.get("is_scam", False),
                "confidence_score": classification.get("confidence", 0.5),
                "factor_scores": scores,
                "summary": self._generate_summary(credibility_score, classification, scam_detection),
                "recommendations": self._generate_recommendations(credibility_score, classification, scam_detection)
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Credibility calculation error: {str(e)}")
            return {
                "credibility_score": 50,
                "credibility_level": "Medium",
                "is_fake": False,
                "is_scam": False,
                "error": str(e),
                "recommendations": ["Verify content from trusted sources"]
            }
    
    def _analyze_language_quality(self, classification: Dict) -> float:
        """Analyze language patterns for credibility indicators"""
        score = 70  # Start with neutral score
        
        if classification:
            techniques = classification.get("manipulation_techniques", [])
            
            # Deduct for manipulation techniques
            if "Emotional Manipulation" in techniques:
                score -= 15
            if "Clickbait Headline" in techniques:
                score -= 10
            if "Fear Mongering" in techniques:
                score -= 20
            if "False Authority" in techniques:
                score -= 15
        
        return max(0, min(100, score))
    
    def _generate_summary(self, score: int, classification: Dict, scam_detection: Dict) -> str:
        """Generate credibility summary"""
        if scam_detection.get("is_scam", False):
            return f"⚠️ SCAM ALERT! This content has very low credibility ({score}/100). Do not engage."
        elif score >= 70:
            return f"✅ High credibility ({score}/100). Content appears legitimate with no major red flags."
        elif score >= 40:
            return f"⚠️ Medium credibility ({score}/100). Some suspicious patterns detected. Verify independently."
        else:
            return f"🚨 Low credibility ({score}/100). Strong indicators of misinformation or scam."
    
    def _generate_recommendations(self, score: int, classification: Dict, scam_detection: Dict) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        if scam_detection.get("is_scam", False):
            recommendations.extend([
                "Do NOT share personal information",
                "Do NOT click on any links",
                "Do NOT send money",
                "Report to cybercrime.gov.in",
                "Block the sender"
            ])
        elif score < 50:
            recommendations.extend([
                "Do not share this content",
                "Verify from official sources before believing",
                "Check fact-checking websites",
                "Look for original sources"
            ])
        elif score < 70:
            recommendations.extend([
                "Verify critical claims independently",
                "Check multiple sources for confirmation",
                "Be cautious before sharing"
            ])
        else:
            recommendations.extend([
                "Content appears reliable, but always practice critical thinking",
                "Share responsibly with proper context"
            ])
        
        return recommendations[:5]  # Return top 5 recommendations