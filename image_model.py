"""
Image-based Deepfake Detection Model
Detects manipulated images, GAN-generated faces, and digital forgeries
"""

import cv2
import numpy as np
from PIL import Image
import torch
import torch.nn.functional as F
from transformers import AutoFeatureExtractor, AutoModelForImageClassification
import logging
from typing import Dict, List, Tuple
import asyncio
from io import BytesIO

logger = logging.getLogger(__name__)

class ImageAnalyzer:
    """
    Analyzes images for deepfake detection and manipulation
    Uses multiple techniques: face detection, noise analysis, GAN detection
    """
    
    def __init__(self):
        # Initialize models for deepfake detection
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Load pre-trained model for deepfake detection
        try:
            self.feature_extractor = AutoFeatureExtractor.from_pretrained(
                "dima806/deepfake_vs_real_image_detection"
            )
            self.model = AutoModelForImageClassification.from_pretrained(
                "dima806/deepfake_vs_real_image_detection"
            ).to(self.device)
            self.model.eval()
        except Exception as e:
            logger.warning(f"Could not load deepfake model: {e}")
            self.model = None
        
        # Initialize face detector
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
    async def detect_deepfake(self, image_data: bytes) -> Dict:
        """
        Main method to detect deepfake in image
        Returns classification results and confidence scores
        """
        try:
            # Convert bytes to image
            image = Image.open(BytesIO(image_data)).convert('RGB')
            
            # Convert to OpenCV format for analysis
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Run multiple detection techniques
            deepfake_score = await self._detect_deepfake_ml(image)
            face_analysis = await self._analyze_faces(cv_image)
            noise_score = await self._analyze_noise_patterns(cv_image)
            compression_artifacts = await self._detect_compression_artifacts(cv_image)
            
            # Combine scores
            combined_score = (
                deepfake_score * 0.4 +
                face_analysis['score'] * 0.3 +
                noise_score * 0.2 +
                compression_artifacts * 0.1
            )
            
            # Determine if image is manipulated
            is_deepfake = combined_score > 0.6
            
            # Generate manipulation techniques detected
            techniques = []
            if deepfake_score > 0.5:
                techniques.append("GAN-generated content detected")
            if face_analysis['score'] > 0.5:
                techniques.append("Face manipulation detected")
            if noise_score > 0.5:
                techniques.append("Inconsistent noise patterns")
            if compression_artifacts > 0.5:
                techniques.append("Multiple compression artifacts")
            
            return {
                "is_fake": is_deepfake,
                "is_deepfake": is_deepfake,
                "confidence_score": combined_score,
                "deepfake_score": deepfake_score,
                "face_analysis_score": face_analysis['score'],
                "noise_score": noise_score,
                "manipulation_techniques": techniques,
                "faces_detected": face_analysis['face_count'],
                "explanation": self._generate_explanation(combined_score, techniques)
            }
            
        except Exception as e:
            logger.error(f"Image analysis error: {str(e)}")
            return {
                "is_fake": False,
                "is_deepfake": False,
                "confidence_score": 0.5,
                "error": str(e),
                "explanation": "Could not analyze image due to technical error"
            }
    
    async def _detect_deepfake_ml(self, image: Image.Image) -> float:
        """Use machine learning model to detect deepfake"""
        if self.model is None:
            return 0.5
        
        try:
            # Preprocess image
            inputs = self.feature_extractor(images=image, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Run inference
            with torch.no_grad():
                outputs = self.model(**inputs)
                probabilities = F.softmax(outputs.logits, dim=-1)
            
            # Get deepfake probability (adjust based on model's label order)
            deepfake_prob = probabilities[0][1].item()  # Assuming index 1 is deepfake
            
            return deepfake_prob
            
        except Exception as e:
            logger.error(f"ML detection error: {e}")
            return 0.5
    
    async def _analyze_faces(self, image: np.ndarray) -> Dict:
        """Analyze faces in image for manipulation signs"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
            )
            
            face_count = len(faces)
            manipulation_score = 0.0
            
            if face_count > 0:
                # Analyze each face for inconsistencies
                for (x, y, w, h) in faces:
                    face_roi = image[y:y+h, x:x+w]
                    
                    # Check for unnatural blurring
                    blur_score = self._detect_blurriness(face_roi)
                    
                    # Check for color inconsistencies
                    color_score = self._check_color_consistency(face_roi)
                    
                    # Edge artifacts (typical of deepfakes)
                    edge_score = self._detect_edge_artifacts(face_roi)
                    
                    manipulation_score = max(manipulation_score, 
                                           (blur_score + color_score + edge_score) / 3)
            
            return {
                'face_count': face_count,
                'score': manipulation_score
            }
            
        except Exception as e:
            logger.error(f"Face analysis error: {e}")
            return {'face_count': 0, 'score': 0.0}
    
    def _detect_blurriness(self, image: np.ndarray) -> float:
        """Detect unnatural blurriness in face region"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Normalize score (low variance = blurry)
        if laplacian_var < 100:
            return 0.8  # Too blurry
        elif laplacian_var > 500:
            return 0.2  # Too sharp
        else:
            return 0.5
    
    def _check_color_consistency(self, image: np.ndarray) -> float:
        """Check for unnatural color patterns"""
        # Convert to HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Check saturation and value consistency
        saturation_std = np.std(hsv[:, :, 1])
        value_std = np.std(hsv[:, :, 2])
        
        # Inconsistent saturation/value may indicate manipulation
        if saturation_std > 50 or value_std > 50:
            return 0.7
        else:
            return 0.3
    
    def _detect_edge_artifacts(self, image: np.ndarray) -> float:
        """Detect unnatural edge artifacts common in deepfakes"""
        # Use Canny edge detection
        edges = cv2.Canny(image, 100, 200)
        
        # Check for unnatural edge patterns
        edge_density = np.sum(edges > 0) / (image.shape[0] * image.shape[1])
        
        # Deepfakes often have unusual edge densities
        if edge_density > 0.3 or edge_density < 0.05:
            return 0.7
        else:
            return 0.3
    
    async def _analyze_noise_patterns(self, image: np.ndarray) -> float:
        """Analyze noise patterns for inconsistencies"""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Calculate noise level
        noise = gray - cv2.GaussianBlur(gray, (5, 5), 0)
        noise_std = np.std(noise)
        
        # Abnormal noise patterns may indicate manipulation
        if noise_std > 30:
            return 0.7
        elif noise_std < 5:
            return 0.6  # Too smooth
        else:
            return 0.3
    
    async def _detect_compression_artifacts(self, image: np.ndarray) -> float:
        """Detect multiple compression artifacts"""
        # Save and reload with different compression to detect artifacts
        _, encoded = cv2.imencode('.jpg', image, [cv2.IMWRITE_JPEG_QUALITY, 90])
        decoded = cv2.imdecode(encoded, 1)
        
        # Calculate difference
        diff = cv2.absdiff(image, decoded)
        diff_score = np.mean(diff) / 255.0
        
        # High difference indicates previous compression
        return min(diff_score * 2, 1.0)
    
    def _generate_explanation(self, score: float, techniques: List[str]) -> str:
        """Generate human-readable explanation"""
        if score > 0.7:
            return "This image shows strong signs of being AI-generated or digitally manipulated. " + \
                   f"Detected issues: {', '.join(techniques)}"
        elif score > 0.5:
            return "This image shows some suspicious patterns that might indicate manipulation. " + \
                   "Consider verifying the source before trusting it."
        else:
            return "No clear signs of manipulation detected in this image. However, always verify content from trusted sources."