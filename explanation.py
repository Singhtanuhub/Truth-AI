"""
Explanation Generator
Creates human-readable explanations for detection results
"""

import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

class ExplanationGenerator:
    """
    Generates detailed, user-friendly explanations
    about why content was flagged as fake or scam
    """
    
    async def generate(self, classification: Dict, scam_result: Dict, 
                      fact_checks: List) -> Dict:
        """
        Generate comprehensive explanation
        """
        try:
            explanation = {
                "summary": "",
                "detailed": "",
                "manipulation_techniques": [],
                "fact_checks": [],
                "recommendations": [],
                "educational_tips": []
            }
            
            # Generate based on content type
            if scam_result.get("is_scam", False):
                explanation = self._generate_scam_explanation(scam_result, explanation)
            elif classification.get("is_fake", False):
                explanation = self._generate_fake_news_explanation(classification, explanation)
            else:
                explanation = self._generate_legitimate_explanation(explanation)
            
            # Add fact-check results
            if fact_checks:
                explanation["fact_checks"] = [
                    f"Fact check: {fc.get('claim', 'Unknown')} - {fc.get('rating', 'Unverified')}"
                    for fc in fact_checks[:3]
                ]
            
            # Add educational tips
            explanation["educational_tips"] = self._get_educational_tips()
            
            return explanation
            
        except Exception as e:
            logger.error(f"Explanation generation error: {str(e)}")
            return {
                "summary": "Unable to generate detailed explanation",
                "detailed": "Please try again later",
                "manipulation_techniques": [],
                "recommendations": ["Verify content from trusted sources"]
            }
    
    def _generate_scam_explanation(self, scam_result: Dict, explanation: Dict) -> Dict:
        """Generate explanation for scam content"""
        scam_types = scam_result.get("scam_types", ["Unknown scam"])
        suspicious = scam_result.get("suspicious_elements", [])
        confidence = scam_result.get("confidence", 0)
        
        explanation["summary"] = f"This message appears to be a {', '.join(scam_types)}. " + \
                                f"Confidence: {confidence*100:.0f}%"
        
        explanation["detailed"] = f"""
        This content shows strong indicators of a financial scam or phishing attempt.
        
        Detected scam types: {', '.join(scam_types)}
        
        Suspicious elements found:
        {chr(10).join(['• ' + elem for elem in suspicious])}
        
        Scammers often use urgency, fear, or greed to manipulate victims into 
        sharing personal information or sending money.
        """
        
        explanation["manipulation_techniques"] = [
            "Urgency creation",
            "Fear mongering",
            "False promises",
            "Impersonation of authority"
        ]
        
        explanation["recommendations"] = [
            "❌ DO NOT share any personal information (Aadhaar, PAN, passwords, OTP)",
            "❌ DO NOT click on any links or download attachments",
            "❌ DO NOT send money or make payments",
            "✅ Report this message to cybercrime.gov.in",
            "✅ Block the sender immediately",
            "✅ Verify independently by contacting the organization directly"
        ]
        
        return explanation
    
    def _generate_fake_news_explanation(self, classification: Dict, explanation: Dict) -> Dict:
        """Generate explanation for fake news"""
        techniques = classification.get("manipulation_techniques", [])
        confidence = classification.get("confidence", 0)
        
        explanation["summary"] = f"This content shows signs of misinformation. " + \
                                f"Confidence: {confidence*100:.0f}%"
        
        explanation["detailed"] = f"""
        This content has been classified as potentially false or misleading.
        
        Detected manipulation techniques:
        {chr(10).join(['• ' + tech for tech in techniques]) if techniques else '• No specific technique detected'}
        
        Fake news often uses emotional language, exaggerated claims, and 
        lacks verifiable sources to spread quickly on social media.
        """
        
        explanation["manipulation_techniques"] = techniques if techniques else [
            "Emotional manipulation",
            "Lack of credible sources",
            "Sensationalist language"
        ]
        
        explanation["recommendations"] = [
            "🔍 Verify information from official sources",
            "📰 Check multiple news outlets before believing",
            "🔗 Look for original sources and citations",
            "❌ Don't share unverified information",
            "✅ Report fake news to fact-checking websites"
        ]
        
        return explanation
    
    def _generate_legitimate_explanation(self, explanation: Dict) -> Dict:
        """Generate explanation for legitimate content"""
        explanation["summary"] = "No significant red flags detected in this content"
        
        explanation["detailed"] = """
        Our analysis did not find clear indicators of misinformation or scams.
        
        However, always practice critical thinking:
        • Verify important claims from official sources
        • Be cautious of content that seems too good to be true
        • Check multiple sources before sharing
        """
        
        explanation["manipulation_techniques"] = ["None detected"]
        
        explanation["recommendations"] = [
            "✅ Continue practicing digital literacy",
            "🔍 Still verify critical information from official sources",
            "📚 Learn about common misinformation techniques",
            "🤝 Help others identify fake news"
        ]
        
        return explanation
    
    def _get_educational_tips(self) -> List[str]:
        """Get educational tips about misinformation"""
        return [
            "💡 Always check the publication date - old news often recirculates as new",
            "💡 Verify images using reverse image search (Google Images)",
            "💡 Check the URL for misspellings or unusual domains",
            "💡 Look for author information and their credentials",
            "💡 Be skeptical of headlines that provoke strong emotions",
            "💡 Use fact-checking websites like AltNews, BoomLive, or FactChecker",
            "💡 In India, report cyber crimes at cybercrime.gov.in"
        ]