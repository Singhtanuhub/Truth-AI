"""
MongoDB Client for storing analysis results
Simplified version that works with or without MongoDB
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import asyncio

logger = logging.getLogger(__name__)

class MongoDBClient:
    """
    MongoDB client with async support
    Falls back to in-memory storage if MongoDB not available
    """
    
    def __init__(self):
        self.connected = False
        self.client = None
        self.db = None
        
        # In-memory fallback storage
        self.memory_storage = {
            'analyses': [],
            'stats': {}
        }
        
        # Try to connect to MongoDB
        try:
            # Try to import motor
            try:
                from motor.motor_asyncio import AsyncIOMotorClient
            except ImportError:
                logger.warning("Motor not installed, using in-memory storage")
                return
            
            # Try to connect (use default localhost if no config)
            import os
            mongodb_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
            
            self.client = AsyncIOMotorClient(mongodb_uri)
            self.db = self.client["misinformation_db"]
            
            # Test connection
            import asyncio
            loop = asyncio.get_event_loop()
            loop.run_until_complete(self.db.command("ping"))
            
            self.connected = True
            logger.info("Connected to MongoDB")
            
        except Exception as e:
            logger.warning(f"MongoDB not available, using in-memory storage: {str(e)}")
            self.connected = False
    
    async def save_analysis_result(self, result: Dict) -> bool:
        """
        Save analysis result to database
        """
        try:
            # Add timestamp if not present
            if 'timestamp' not in result:
                result['timestamp'] = datetime.now().isoformat()
            
            if self.connected and self.db is not None:
                collection = self.db.analyses
                await collection.insert_one(result)
                logger.info(f"Saved analysis to MongoDB: {result.get('analysis_id', 'unknown')}")
            else:
                # Store in memory
                self.memory_storage['analyses'].append(result)
                # Keep only last 1000 analyses
                if len(self.memory_storage['analyses']) > 1000:
                    self.memory_storage['analyses'] = self.memory_storage['analyses'][-1000:]
                logger.info(f"Saved analysis to memory: {result.get('analysis_id', 'unknown')}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to save analysis: {str(e)}")
            return False
    
    async def get_daily_stats(self) -> Dict:
        """
        Get daily statistics
        """
        try:
            today = datetime.now().date()
            week_ago = today - timedelta(days=7)
            
            stats = {
                'total_analyses': 0,
                'fake_count': 0,
                'scam_count': 0,
                'deepfake_count': 0,
                'avg_credibility': 50,
                'daily_trends': []
            }
            
            if self.connected and self.db is not None:
                try:
                    collection = self.db.analyses
                    
                    # Get total count
                    stats['total_analyses'] = await collection.count_documents({})
                    
                    # Get fake count
                    stats['fake_count'] = await collection.count_documents({'is_fake': True})
                    
                    # Get scam count
                    stats['scam_count'] = await collection.count_documents({'is_scam': True})
                    
                    # Get deepfake count
                    stats['deepfake_count'] = await collection.count_documents({'is_deepfake': True})
                    
                    # Get average credibility
                    pipeline = [
                        {'$group': {'_id': None, 'avg_score': {'$avg': '$credibility_score'}}}
                    ]
                    result = await collection.aggregate(pipeline).to_list(length=1)
                    if result and result[0].get('avg_score'):
                        stats['avg_credibility'] = int(result[0]['avg_score'])
                    
                except Exception as e:
                    logger.warning(f"MongoDB query error: {e}, using memory fallback")
                    self.connected = False
            
            # Use memory storage if MongoDB not connected or query failed
            if not self.connected:
                analyses = self.memory_storage['analyses']
                stats['total_analyses'] = len(analyses)
                stats['fake_count'] = sum(1 for a in analyses if a.get('is_fake', False))
                stats['scam_count'] = sum(1 for a in analyses if a.get('is_scam', False))
                stats['deepfake_count'] = sum(1 for a in analyses if a.get('is_deepfake', False))
                
                if analyses:
                    avg_score = sum(a.get('credibility_score', 50) for a in analyses) / len(analyses)
                    stats['avg_credibility'] = int(avg_score)
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get stats: {str(e)}")
            return {
                'total_analyses': 0,
                'fake_count': 0,
                'scam_count': 0,
                'deepfake_count': 0,
                'avg_credibility': 50,
                'daily_trends': []
            }
    
    async def get_recent_analyses(self, limit: int = 10) -> List[Dict]:
        """
        Get recent analyses
        """
        try:
            if self.connected and self.db is not None:
                try:
                    collection = self.db.analyses
                    cursor = collection.find().sort('timestamp', -1).limit(limit)
                    return await cursor.to_list(length=limit)
                except:
                    return self.memory_storage['analyses'][-limit:]
            else:
                return self.memory_storage['analyses'][-limit:]
                
        except Exception as e:
            logger.error(f"Failed to get recent analyses: {str(e)}")
            return []
    
    async def get_analysis_by_id(self, analysis_id: str) -> Optional[Dict]:
        """
        Get analysis by ID
        """
        try:
            if self.connected and self.db is not None:
                try:
                    collection = self.db.analyses
                    return await collection.find_one({'analysis_id': analysis_id})
                except:
                    pass
            
            # Search in memory
            for analysis in self.memory_storage['analyses']:
                if analysis.get('analysis_id') == analysis_id:
                    return analysis
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get analysis: {str(e)}")
            return None
    
    async def update_analysis(self, analysis_id: str, updates: Dict) -> bool:
        """
        Update an existing analysis
        """
        try:
            if self.connected and self.db is not None:
                try:
                    collection = self.db.analyses
                    result = await collection.update_one(
                        {'analysis_id': analysis_id},
                        {'$set': updates}
                    )
                    return result.modified_count > 0
                except:
                    pass
            
            # Update in memory
            for i, analysis in enumerate(self.memory_storage['analyses']):
                if analysis.get('analysis_id') == analysis_id:
                    self.memory_storage['analyses'][i].update(updates)
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to update analysis: {str(e)}")
            return False
    
    async def delete_old_analyses(self, days: int = 90) -> int:
        """
        Delete analyses older than specified days
        """
        try:
            cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
            deleted_count = 0
            
            if self.connected and self.db is not None:
                try:
                    collection = self.db.analyses
                    result = await collection.delete_many({'timestamp': {'$lt': cutoff_date}})
                    deleted_count = result.deleted_count
                except:
                    pass
            
            # Clean memory storage
            self.memory_storage['analyses'] = [
                a for a in self.memory_storage['analyses']
                if a.get('timestamp', '') >= cutoff_date
            ]
            
            logger.info(f"Deleted {deleted_count} old analyses")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Failed to delete old analyses: {str(e)}")
            return 0


# Create a singleton instance
_db_client = None

def get_db_client() -> MongoDBClient:
    """Get or create database client singleton"""
    global _db_client
    if _db_client is None:
        _db_client = MongoDBClient()
    return _db_client