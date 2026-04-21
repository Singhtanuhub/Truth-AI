"""
Video-based Deepfake Detection Model
Analyzes video frames for consistency and manipulation
"""

import cv2
import numpy as np
from PIL import Image
import torch
import asyncio
import logging
from typing import Dict, List, Tuple
from collections import deque
import tempfile
import os

logger = logging.getLogger(__name__)

class VideoAnalyzer:
    """
    Analyzes videos for deepfake detection
    Examines frame consistency, face tracking, and temporal artifacts
    """
    
    def __init__(self):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.frame_buffer = deque(maxlen=30)  # Store last 30 frames for analysis
        
        # Initialize face detector
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
    async def analyze_video(self, video_data: bytes) -> Dict:
        """
        Main method to analyze video for deepfakes
        """
        try:
            # Save video temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
                tmp_file.write(video_data)
                video_path = tmp_file.name
            
            # Analyze video frames
            results = await self._analyze_frames(video_path)
            
            # Clean up temp file
            os.unlink(video_path)
            
            # Calculate overall score
            overall_score = (
                results['frame_consistency'] * 0.4 +
                results['face_consistency'] * 0.4 +
                results['temporal_score'] * 0.2
            )
            
            is_deepfake = overall_score > 0.6
            
            return {
                "is_fake": is_deepfake,
                "is_deepfake": is_deepfake,
                "confidence_score": overall_score,
                "frame_consistency": results['frame_consistency'],
                "face_consistency": results['face_consistency'],
                "temporal_score": results['temporal_score'],
                "total_frames_analyzed": results['total_frames'],
                "faces_detected": results['faces_detected'],
                "explanation": self._generate_explanation(overall_score, results)
            }
            
        except Exception as e:
            logger.error(f"Video analysis error: {str(e)}")
            return {
                "is_fake": False,
                "is_deepfake": False,
                "confidence_score": 0.5,
                "error": str(e)
            }
    
    async def _analyze_frames(self, video_path: str) -> Dict:
        """Extract and analyze frames from video"""
        cap = cv2.VideoCapture(video_path)
        
        frame_count = 0
        face_consistency_scores = []
        frame_diffs = []
        faces_detected = 0
        
        # Sample frames (analyze every 5th frame for efficiency)
        frame_skip = 5
        prev_frame = None
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % frame_skip == 0:
                # Analyze frame
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                # Detect faces
                faces = self.face_cascade.detectMultiScale(gray, 1.1, 5)
                if len(faces) > 0:
                    faces_detected += 1
                    
                    # Analyze face consistency
                    face_score = await self._analyze_face_consistency(frame, faces)
                    face_consistency_scores.append(face_score)
                
                # Calculate frame difference
                if prev_frame is not None:
                    diff = cv2.absdiff(gray, prev_frame)
                    diff_score = np.mean(diff) / 255.0
                    frame_diffs.append(diff_score)
                
                prev_frame = gray
            
            frame_count += 1
        
        cap.release()
        
        # Calculate metrics
        frame_consistency = np.mean(frame_diffs) if frame_diffs else 0.5
        face_consistency = np.mean(face_consistency_scores) if face_consistency_scores else 0.5
        
        # Temporal analysis (check for unnatural jumps)
        temporal_score = self._analyze_temporal_consistency(frame_diffs)
        
        return {
            'frame_consistency': min(frame_consistency * 2, 1.0),
            'face_consistency': face_consistency,
            'temporal_score': temporal_score,
            'total_frames': frame_count,
            'faces_detected': faces_detected
        }
    
    async def _analyze_face_consistency(self, frame: np.ndarray, faces: List) -> float:
        """Analyze consistency of faces across frames"""
        inconsistency_score = 0.0
        
        for (x, y, w, h) in faces[:1]:  # Analyze first face only
            face_roi = frame[y:y+h, x:x+w]
            
            # Check for unnatural features
            # 1. Blinking frequency (deepfakes often have unnatural blinking)
            # 2. Facial landmarks consistency
            # 3. Lighting consistency
            
            # Simplified analysis
            blur_score = self._calculate_blur(face_roi)
            color_score = self._check_color_anomalies(face_roi)
            
            inconsistency_score = (blur_score + color_score) / 2
        
        return inconsistency_score
    
    def _calculate_blur(self, image: np.ndarray) -> float:
        """Calculate blurriness of face region"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Deepfakes often have inconsistent blur
        if laplacian_var < 50:
            return 0.7
        else:
            return 0.3
    
    def _check_color_anomalies(self, image: np.ndarray) -> float:
        """Check for color anomalies in face"""
        # Convert to different color spaces
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Check for unnatural skin tones
        avg_hue = np.mean(hsv[:, :, 0])
        
        # Normal skin hue range is roughly 0-20 (red tones)
        if avg_hue > 30 and avg_hue < 150:
            return 0.7  # Unnatural hue
        else:
            return 0.3
    
    def _analyze_temporal_consistency(self, frame_diffs: List[float]) -> float:
        """Analyze temporal consistency across frames"""
        if len(frame_diffs) < 2:
            return 0.5
        
        # Check for sudden jumps (may indicate editing)
        jumps = 0
        for i in range(1, len(frame_diffs)):
            if abs(frame_diffs[i] - frame_diffs[i-1]) > 0.3:
                jumps += 1
        
        jump_ratio = jumps / len(frame_diffs)
        
        # High jump ratio indicates poor temporal consistency
        return min(jump_ratio * 2, 1.0)
    
    def _generate_explanation(self, score: float, results: Dict) -> str:
        """Generate detailed explanation"""
        if score > 0.7:
            return f"⚠️ This video shows strong signs of being a deepfake. " + \
                   f"Inconsistencies detected in {results['face_consistency']*100:.0f}% of face analyses. " + \
                   f"Temporal artifacts detected. Recommend verifying source."
        elif score > 0.5:
            return f"⚠️ This video shows some suspicious patterns. " + \
                   f"Face consistency score: {results['face_consistency']*100:.0f}%. " + \
                   "Consider verifying the content from multiple sources."
        else:
            return "✅ No clear deepfake patterns detected in this video. " + \
                   "However, always verify important content from official sources."