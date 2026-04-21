"""
Google Fact Check API Integration
"""

import logging
from typing import Dict, List, Optional
import asyncio

logger = logging.getLogger(__name__)


class FactCheckAPI:
    """
    Simplified Fact Check API
    """
    
    def __init__(self):
        # Local fact-check database
        self.local_fact_db = {
            "covid vaccine causes infertility": {
                "rating": "False",
                "source": "WHO",
                "explanation": "No scientific evidence supports this claim."
            },
            "kyc update last chance": {
                "rating": "Scam",
                "source": "RBI",
                "explanation": "Banks never ask for KYC updates via SMS/Email."
            },
            "lottery winner": {
                "rating": "Scam",
                "source": "Cyber Cell",
                "explanation": "You cannot win a lottery you didn't enter."
            }
        }
    
    async def check_claim(self, text: str) -> Optional[Dict]:
        """Check a claim against fact-check database"""
        text_lower = text.lower()
        
        for key, value in self.local_fact_db.items():
            if key in text_lower:
                return {
                    "claim": key,
                    "rating": value["rating"],
                    "source": value["source"],
                    "explanation": value["explanation"],
                    "source_type": "local_db"
                }
        
        return None
    
    async def check_claims(self, claims: List[str]) -> List[Dict]:
        """Check multiple claims"""
        results = []
        for claim in claims:
            result = await self.check_claim(claim)
            if result:
                results.append(result)
        return results