"""
Financial Scam and Phishing Detector
Specialized in detecting fraud messages, phishing attempts, and financial scams
"""

import re
import logging
from typing import Dict, List, Tuple
from transformers import pipeline
import asyncio

logger = logging.getLogger(__name__)

class ScamDetector:
    """
    Specialized detector for financial scams and phishing attempts
    Common in Indian context: KYC scams, lottery scams, job frauds
    """
    
    def __init__(self):
        # Initialize scam detection model
        try:
            self.scam_classifier = pipeline(
                "text-classification",
                model="mrm8488/bert-tiny-finetuned-sms-spam"
            )
        except:
            self.scam_classifier = None
        
        # Indian scam patterns
        self.indian_scam_patterns = {
            'kyc_scam': [
                r'kyc.*(expir|update|verify)',
                r'(bank|account).*block',
                r'update.*pan.*card',
                r'aadhaar.*(verify|update)'
            ],
            'lottery_scam': [
                r'(won|lucky|winner).*(lakh|crore)',
                r'lottery.*prize',
                r'claim.*reward',
                r'congratulations.*winner'
            ],
            'job_scam': [
                r'(work from home|online job).*(earn|income)',
                r'part time.*(lakh|money)',
                r'data entry.*salary',
                r'registration.*fee.*job'
            ],
            'investment_scam': [
                r'(double|multiply).*money',
                r'guaranteed.*return',
                r'crypto.*investment',
                r'stock.*(tip|recommendation)'
            ],
            'impersonation': [
                r'(government|official).*(scheme|subsidy)',
                r'(income tax|electricity).*(refund|bill)',
                r'dear.*customer.*(update|verify)'
            ]
        }
        
        # Red flags for scam detection
        self.red_flags = [
            'urgent action required',
            'verify your account',
            'click here immediately',
            'limited time offer',
            'send money now',
            'share your otp',
            'confidential information',
            'unlock your account'
        ]
        
    async def detect(self, text: str) -> Dict:
        """
        Detect if text contains scam or phishing content
        """
        try:
            # Run multiple detection methods
            ml_score = await self._ml_classification(text)
            pattern_score = await self._pattern_matching(text)
            red_flag_score = await self._check_red_flags(text)
            urgency_score = await self._analyze_urgency(text)
            
            # Combine scores with weights
            total_score = (
                ml_score * 0.3 +
                pattern_score * 0.3 +
                red_flag_score * 0.25 +
                urgency_score * 0.15
            )
            
            # Identify scam types
            scam_types = self._identify_scam_types(text)
            
            # Extract suspicious elements
            suspicious_elements = self._extract_suspicious_elements(text)
            
            is_scam = total_score > 0.6
            
            return {
                "is_scam": is_scam,
                "confidence": total_score,
                "scam_probability": total_score,
                "scam_types": scam_types,
                "suspicious_elements": suspicious_elements,
                "ml_score": ml_score,
                "pattern_score": pattern_score,
                "red_flag_score": red_flag_score,
                "explanation": self._generate_scam_explanation(total_score, scam_types, suspicious_elements)
            }
            
        except Exception as e:
            logger.error(f"Scam detection error: {str(e)}")
            return {
                "is_scam": False,
                "confidence": 0.0,
                "error": str(e)
            }
    
    async def _ml_classification(self, text: str) -> float:
        """Use ML model for scam classification"""
        if self.scam_classifier is None:
            return 0.5
        
        try:
            result = await asyncio.to_thread(self.scam_classifier, text[:512])
            
            # Extract spam probability
            if result and len(result) > 0:
                if result[0]['label'].lower() == 'spam':
                    return result[0]['score']
                else:
                    return 1 - result[0]['score']
            
            return 0.5
            
        except Exception as e:
            logger.error(f"ML classification error: {e}")
            return 0.5
    
    async def _pattern_matching(self, text: str) -> float:
        """Match against known scam patterns"""
        text_lower = text.lower()
        matches = 0
        total_patterns = 0
        
        for scam_type, patterns in self.indian_scam_patterns.items():
            for pattern in patterns:
                total_patterns += 1
                if re.search(pattern, text_lower):
                    matches += 1
        
        if total_patterns > 0:
            score = matches / total_patterns
            return min(score, 1.0)
        return 0.0
    
    async def _check_red_flags(self, text: str) -> float:
        """Check for common scam red flags"""
        text_lower = text.lower()
        red_flags_found = 0
        
        for flag in self.red_flags:
            if flag in text_lower:
                red_flags_found += 1
        
        score = red_flags_found / len(self.red_flags)
        return min(score, 1.0)
    
    async def _analyze_urgency(self, text: str) -> float:
        """Analyze urgency indicators in text"""
        urgency_indicators = [
            r'immediate(ly)?', r'asap', r'urgent', r'today only',
            r'within.*hours?', r'limited time', r'act now',
            r'expire.*soon', r'last chance'
        ]
        
        text_lower = text.lower()
        urgency_count = 0
        
        for indicator in urgency_indicators:
            if re.search(indicator, text_lower):
                urgency_count += 1
        
        # Also check for caps (SHOUTING)
        caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
        if caps_ratio > 0.3:  # More than 30% caps
            urgency_count += 1
        
        score = min(urgency_count / 5, 1.0)
        return score
    
    def _identify_scam_types(self, text: str) -> List[str]:
        """Identify specific scam types present"""
        text_lower = text.lower()
        detected_types = []
        
        for scam_type, patterns in self.indian_scam_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    # Convert type to readable format
                    readable_type = scam_type.replace('_', ' ').title()
                    if readable_type not in detected_types:
                        detected_types.append(readable_type)
                    break
        
        return detected_types if detected_types else ["Suspicious Content"]
    
    def _extract_suspicious_elements(self, text: str) -> List[str]:
        """Extract suspicious elements like phone numbers, links, etc."""
        suspicious = []
        
        # Check for phone numbers
        phone_pattern = r'[6-9]\d{9}'
        if re.search(phone_pattern, text):
            suspicious.append("Phone number detected")
        
        # Check for URLs
        url_pattern = r'https?://[^\s]+'
        if re.search(url_pattern, text):
            suspicious.append("External link detected")
        
        # Check for money mentions
        money_pattern = r'(?:₹|Rs\.?\s*)\d+(?:[.,]\d+)?(?:[kKmMlL]?|\s*(?:lakh|crore|thousand))?'
        if re.search(money_pattern, text):
            suspicious.append("Financial amount mentioned")
        
        # Check for personal info requests
        personal_info = ['aadhaar', 'pan', 'password', 'otp', 'credit card', 'debit card']
        for info in personal_info:
            if info in text.lower():
                suspicious.append(f"Request for {info.upper()}")
                break
        
        return suspicious
    
    def _generate_scam_explanation(self, score: float, scam_types: List[str], 
                                   suspicious: List[str]) -> str:
        """Generate user-friendly scam explanation"""
        if score > 0.8:
            return f"🚨 HIGH RISK SCAM DETECTED!\n\nThis message shows strong signs of a {', '.join(scam_types)}. " + \
                   f"Suspicious elements found: {', '.join(suspicious)}.\n\n" + \
                   "DO NOT share any personal information, click on links, or send money."
        elif score > 0.5:
            return f"⚠️ Suspicious content detected. This appears to be a potential {', '.join(scam_types)}. " + \
                   f"Watch out for: {', '.join(suspicious)}.\n\n" + \
                   "Verify independently before taking any action."
        else:
            return "No clear scam indicators detected. Always remain cautious with unsolicited messages."