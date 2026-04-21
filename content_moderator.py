"""
Content Moderation System
Filters, validates, and manages content quality
"""

import re
import logging
from typing import Dict, List, Tuple
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class ContentModerator:
    """
    Multi-layer content moderation system
    """
    
    def __init__(self):
        # Blocked categories
        self.blocked_categories = [
            'hate_speech', 'violence', 'self_harm', 
            'child_safety', 'harassment', 'illegal_activities'
        ]
        
        # Sensitive keywords (India-specific)
        self.sensitive_keywords = {
            'hate_speech': [
                'religious slur', 'caste discrimination',
                'communal violence', 'regional hatred'
            ],
            'violence': [
                'kill', 'murder', 'attack', 'bomb',
                'terrorism', 'riot', 'weapon'
            ],
            'scam': [
                'lottery', 'free money', 'kyc update',
                'bank account blocked', 'otp share'
            ]
        }
        
        # Rate limiting
        self.user_requests = {}
        
    async def moderate_content(self, text: str, user_id: str = None) -> Dict:
        """
        Main moderation function
        """
        results = {
            'is_allowed': True,
            'blocked_reasons': [],
            'moderation_score': 0,
            'requires_human_review': False,
            'action': 'allow'  # allow, block, review
        }
        
        # 1. Check rate limits
        if user_id:
            rate_check = self._check_rate_limit(user_id)
            if not rate_check['allowed']:
                results['is_allowed'] = False
                results['blocked_reasons'].append("Rate limit exceeded")
                results['action'] = 'block'
                return results
        
        # 2. Check for blocked content
        blocked_check = self._check_blocked_content(text)
        if blocked_check['has_blocked']:
            results['is_allowed'] = False
            results['blocked_reasons'].extend(blocked_check['reasons'])
            results['action'] = 'block'
            return results
        
        # 3. Check for sensitive content (needs review)
        sensitive_check = self._check_sensitive_content(text)
        if sensitive_check['score'] > 0.7:
            results['requires_human_review'] = True
            results['moderation_score'] = sensitive_check['score']
            results['action'] = 'review'
        
        # 4. Check for scam indicators
        scam_check = self._check_scam_patterns(text)
        if scam_check['is_scam']:
            results['moderation_score'] = scam_check['confidence']
            results['action'] = 'flag'
        
        return results
    
    def _check_rate_limit(self, user_id: str) -> Dict:
        """Prevent API abuse"""
        now = datetime.now()
        minute_ago = now - timedelta(minutes=1)
        
        # Clean old entries
        self.user_requests = {
            uid: times for uid, times in self.user_requests.items()
            if any(t > minute_ago for t in times)
        }
        
        # Check rate
        if user_id not in self.user_requests:
            self.user_requests[user_id] = []
        
        # Limit: 10 requests per minute
        if len(self.user_requests[user_id]) >= 10:
            return {'allowed': False, 'message': 'Too many requests'}
        
        self.user_requests[user_id].append(now)
        return {'allowed': True}
    
    def _check_blocked_content(self, text: str) -> Dict:
        """Check for absolutely blocked content"""
        text_lower = text.lower()
        blocked_reasons = []
        
        # Check for illegal content
        illegal_patterns = [
            (r'child\s+porn', 'child_safety'),
            (r'terrorist\s+attack\s+plan', 'terrorism'),
            (r'how\s+to\s+make\s+bomb', 'violence'),
        ]
        
        for pattern, reason in illegal_patterns:
            if re.search(pattern, text_lower):
                blocked_reasons.append(reason)
        
        return {
            'has_blocked': len(blocked_reasons) > 0,
            'reasons': blocked_reasons
        }
    
    def _check_sensitive_content(self, text: str) -> Dict:
        """Check for content that needs review"""
        score = 0
        reasons = []
        
        # Check for hate speech indicators
        hate_indicators = ['hate', 'kill all', 'destroy', 'eliminate']
        for indicator in hate_indicators:
            if indicator in text.lower():
                score += 0.3
                reasons.append('potential_hate_speech')
        
        # Check for violence indicators
        violence_words = ['attack', 'violent', 'blood', 'weapon']
        for word in violence_words:
            if word in text.lower():
                score += 0.2
                reasons.append('potential_violence')
        
        return {
            'score': min(score, 1.0),
            'reasons': reasons
        }
    
    def _check_scam_patterns(self, text: str) -> Dict:
        """Check for scam patterns"""
        text_lower = text.lower()
        confidence = 0
        scam_type = None
        
        # KYC Scam
        if 'kyc' in text_lower and ('update' in text_lower or 'expire' in text_lower):
            confidence = 0.8
            scam_type = 'kyc_scam'
        
        # Lottery Scam
        elif 'lottery' in text_lower or 'winner' in text_lower:
            confidence = 0.9
            scam_type = 'lottery_scam'
        
        # Bank Scam
        elif ('bank' in text_lower or 'account' in text_lower) and ('block' in text_lower or 'otp' in text_lower):
            confidence = 0.85
            scam_type = 'bank_scam'
        
        return {
            'is_scam': confidence > 0.7,
            'confidence': confidence,
            'scam_type': scam_type
        }


class HumanModerationQueue:
    """
    Queue for content requiring human review
    """
    
    def __init__(self):
        self.review_queue = []
        self.reviewed_items = []
        
    async def add_for_review(self, content: Dict, analysis_result: Dict):
        """Add content to human review queue"""
        review_item = {
            'content_id': analysis_result.get('analysis_id'),
            'content': content,
            'analysis_result': analysis_result,
            'submitted_at': datetime.now().isoformat(),
            'status': 'pending',
            'priority': self._calculate_priority(analysis_result)
        }
        self.review_queue.append(review_item)
        return review_item
    
    def _calculate_priority(self, analysis_result: Dict) -> str:
        """Calculate review priority"""
        credibility = analysis_result.get('credibility_score', 50)
        
        if credibility < 30:
            return 'high'
        elif credibility < 60:
            return 'medium'
        else:
            return 'low'
    
    async def get_pending_reviews(self, limit: int = 10) -> List[Dict]:
        """Get items pending review"""
        return self.review_queue[:limit]
    
    async def submit_review(self, content_id: str, decision: Dict):
        """Submit human review decision"""
        for item in self.review_queue:
            if item['content_id'] == content_id:
                item['status'] = 'reviewed'
                item['decision'] = decision
                item['reviewed_at'] = datetime.now().isoformat()
                self.reviewed_items.append(item)
                self.review_queue.remove(item)
                return True
        return False


class ModerationAnalytics:
    """
    Track moderation effectiveness
    """
    
    def __init__(self):
        self.stats = {
            'total_processed': 0,
            'blocked_count': 0,
            'review_count': 0,
            'false_positives': 0,
            'false_negatives': 0,
            'avg_response_time': 0
        }
        
    def record_moderation(self, result: Dict):
        """Record moderation result for analytics"""
        self.stats['total_processed'] += 1
        
        if result.get('action') == 'block':
            self.stats['blocked_count'] += 1
        elif result.get('action') == 'review':
            self.stats['review_count'] += 1
    
    def get_stats(self) -> Dict:
        """Get moderation statistics"""
        return {
            **self.stats,
            'block_rate': (self.stats['blocked_count'] / max(self.stats['total_processed'], 1)) * 100,
            'review_rate': (self.stats['review_count'] / max(self.stats['total_processed'], 1)) * 100
        }