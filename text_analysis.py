"""
Simplified Text Analysis Model - No External Dependencies
"""

import re
import logging
from typing import Dict, List
import asyncio

logger = logging.getLogger(__name__)

class TextAnalyzer:
    """Simple text analyzer that always works"""
    
    def __init__(self):
        # Scam keywords
        self.scam_keywords = [
            'urgent', 'lottery', 'winner', 'bank account', 'verify now',
            'click here', 'limited time', 'free money', 'investment',
            'crypto', 'bitcoin', 'send money', 'otp', 'password',
            'kyc update', 'account blocked', 'deactivated', 'immediately',
            'congratulations', 'prize', 'claim', 'reward', 'lakh', 'crore'
        ]
        
        # Fake news indicators
        self.fake_indicators = [
            'breaking', 'shocking', 'unbelievable', 'viral', 'must share',
            'doctors hate', 'they don\'t want you to know', 'secret revealed',
            'miracle cure', 'government hiding', 'mainstream media won\'t tell'
        ]
        
    async def analyze(self, text: str) -> Dict:
        """Analyze text for scams and fake news"""
        try:
            text_lower = text.lower()
            
            # Calculate scam score
            scam_matches = sum(1 for keyword in self.scam_keywords if keyword in text_lower)
            scam_score = min(scam_matches / len(self.scam_keywords), 1.0)
            
            # Calculate fake news score
            fake_matches = sum(1 for indicator in self.fake_indicators if indicator in text_lower)
            fake_score = min(fake_matches / len(self.fake_indicators), 1.0)
            
            # Check for urgency words
            urgency_words = ['urgent', 'immediately', 'asap', 'right now', 'today only']
            urgency_score = sum(1 for word in urgency_words if word in text_lower) / len(urgency_words)
            
            # Check for money mentions
            money_patterns = [r'\d+\s*(lakh|crore|thousand|hundred)', r'₹\d+', r'Rs\.?\s*\d+']
            money_score = 0
            for pattern in money_patterns:
                if re.search(pattern, text_lower):
                    money_score = 0.5
                    break
            
            # Combine scores
            total_score = (scam_score * 0.4 + fake_score * 0.3 + urgency_score * 0.2 + money_score * 0.1)
            
            # Determine if fake or scam
            is_fake = total_score > 0.5
            is_scam = scam_score > 0.4
            
            # Extract manipulation techniques
            techniques = []
            if urgency_score > 0.3:
                techniques.append("False Urgency")
            if fake_score > 0.3:
                techniques.append("Sensational Claims")
            if scam_score > 0.3:
                techniques.append("Financial Scam Pattern")
            if money_score > 0:
                techniques.append("Monetary Promise")
            
            # Extract suspicious elements
            suspicious = []
            if re.search(r'https?://|www\.', text_lower):
                suspicious.append("External link detected")
            if re.search(r'\d{10}', text_lower):
                suspicious.append("Phone number detected")
            if 'otp' in text_lower or 'password' in text_lower:
                suspicious.append("Request for sensitive information")
            
            return {
                "is_fake": is_fake,
                "is_scam": is_scam,
                "confidence": total_score,
                "fake_score": fake_score,
                "scam_score": scam_score,
                "manipulation_techniques": techniques,
                "suspicious_elements": suspicious,
                "credibility_score": int((1 - total_score) * 100),
                "explanation": {
                    "summary": self._generate_summary(is_fake, is_scam, total_score),
                    "detailed": self._generate_detailed_explanation(is_fake, is_scam, techniques, suspicious),
                    "manipulation_techniques": techniques
                },
                "recommendations": self._generate_recommendations(is_fake, is_scam),
                "extracted_claims": self._extract_claims(text)
            }
            
        except Exception as e:
            logger.error(f"Analysis error: {str(e)}")
            return {
                "is_fake": False,
                "is_scam": False,
                "confidence": 0.5,
                "credibility_score": 50,
                "error": str(e),
                "explanation": {
                    "summary": "Analysis completed with basic detection",
                    "detailed": "Using simplified detection model"
                },
                "recommendations": ["Verify content from trusted sources"]
            }
    
    def _generate_summary(self, is_fake: bool, is_scam: bool, score: float) -> str:
        """Generate summary"""
        if is_scam:
            return f"⚠️ SCAM ALERT! This message shows strong signs of fraud (confidence: {score*100:.0f}%)"
        elif is_fake:
            return f"⚠️ MISINFORMATION DETECTED! This content appears to be fake (confidence: {score*100:.0f}%)"
        else:
            return f"✅ Content appears legitimate (confidence: {(1-score)*100:.0f}%)"
    
    def _generate_detailed_explanation(self, is_fake: bool, is_scam: bool, techniques: list, suspicious: list) -> str:
        """Generate detailed explanation"""
        explanation = ""
        
        if is_scam:
            explanation = "This message contains multiple indicators of a financial scam.\n\n"
            explanation += "**Red flags detected:**\n"
            for tech in techniques:
                explanation += f"• {tech}\n"
            for sus in suspicious:
                explanation += f"• {sus}\n"
            explanation += "\nScammers often create urgency to prevent you from thinking clearly."
        
        elif is_fake:
            explanation = "This content shows patterns commonly found in fake news.\n\n"
            explanation += "**Manipulation techniques detected:**\n"
            for tech in techniques:
                explanation += f"• {tech}\n"
            explanation += "\nFake news often uses emotional language and sensational claims."
        
        else:
            explanation = "No significant red flags were detected in this content.\n\n"
            explanation += "However, always verify important information from official sources."
        
        return explanation
    
    def _generate_recommendations(self, is_fake: bool, is_scam: bool) -> List[str]:
        """Generate recommendations"""
        if is_scam:
            return [
                "❌ DO NOT share any personal information (Aadhaar, PAN, OTP, password)",
                "❌ DO NOT click on any links or download attachments",
                "❌ DO NOT send money or make payments",
                "✅ Report this message to cybercrime.gov.in",
                "✅ Block the sender immediately",
                "✅ Warn friends and family about this scam"
            ]
        elif is_fake:
            return [
                "🔍 Verify information from official government sources",
                "📰 Check multiple news outlets before believing",
                "❌ Do not share unverified information",
                "✅ Report fake news to fact-checking websites like AltNews or BoomLive",
                "💡 Use PIB Fact Check to verify government-related news"
            ]
        else:
            return [
                "✅ Content appears legitimate, but always practice critical thinking",
                "🔍 Verify important claims from official sources",
                "📚 Learn to identify common misinformation techniques",
                "🤝 Help others by sharing fact-checking resources"
            ]
    
    def _extract_claims(self, text: str) -> List[str]:
        """Extract claims for fact-checking"""
        sentences = re.split(r'[.!?]+', text)
        claims = []
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence.split()) > 5:
                claims.append(sentence)
        return claims[:3]