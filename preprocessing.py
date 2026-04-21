"""
Data Preprocessing Utilities
(No external dependencies - works without NLTK, BeautifulSoup)
"""

import re
import cv2
import numpy as np
from PIL import Image
import io
from typing import Union, Tuple, Optional, List, Dict
import logging
import html
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class TextPreprocessor:
    """
    Preprocesses text content for analysis
    No external dependencies - uses regex and simple tokenization
    """
    
    def __init__(self):
        # Patterns for cleaning
        self.url_pattern = re.compile(r'https?://\S+|www\.\S+')
        self.email_pattern = re.compile(r'\S+@\S+')
        self.phone_pattern = re.compile(r'\+?\d{10,13}')
        self.mention_pattern = re.compile(r'@\w+')
        self.hashtag_pattern = re.compile(r'#\w+')
        self.number_pattern = re.compile(r'\d+')
        self.special_chars = re.compile(r'[^\w\s.,!?;:]')
        self.whitespace_pattern = re.compile(r'\s+')
        
        # Simple stopwords list (English)
        self.stop_words = {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
            'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
            'to', 'was', 'were', 'will', 'with', 'i', 'you', 'we', 'they',
            'this', 'that', 'these', 'those', 'some', 'any', 'no', 'very'
        }
        
    async def preprocess(self, text: str, clean_level: str = 'standard') -> dict:
        """
        Main preprocessing method
        clean_level: 'minimal', 'standard', 'aggressive'
        """
        original_text = text
        
        # Store metadata
        metadata = {
            'original_length': len(text),
            'word_count': len(text.split()),
            'has_urls': bool(self.url_pattern.search(text)),
            'has_emails': bool(self.email_pattern.search(text)),
            'has_phone': bool(self.phone_pattern.search(text)),
            'has_mentions': bool(self.mention_pattern.search(text)),
            'has_hashtags': bool(self.hashtag_pattern.search(text))
        }
        
        # Apply cleaning based on level
        if clean_level == 'minimal':
            text = self._minimal_clean(text)
        elif clean_level == 'standard':
            text = self._standard_clean(text)
        else:  # aggressive
            text = self._aggressive_clean(text)
        
        # Simple tokenization (split by whitespace)
        tokens = text.split()
        
        # Remove stopwords for aggressive cleaning
        tokens_no_stopwords = [token for token in tokens if token.lower() not in self.stop_words]
        
        return {
            'original_text': original_text,
            'cleaned_text': text,
            'tokens': tokens,
            'tokens_no_stopwords': tokens_no_stopwords,
            'metadata': metadata,
            'text_length': len(text),
            'word_count': len(tokens)
        }
    
    def _minimal_clean(self, text: str) -> str:
        """Minimal cleaning - only remove obvious noise"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = self.whitespace_pattern.sub(' ', text)
        
        return text.strip()
    
    def _standard_clean(self, text: str) -> str:
        """Standard cleaning for most use cases"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = self.url_pattern.sub('', text)
        
        # Remove emails
        text = self.email_pattern.sub('', text)
        
        # Remove phone numbers (but mark as indicator)
        text = self.phone_pattern.sub('[PHONE]', text)
        
        # Replace mentions with placeholder
        text = self.mention_pattern.sub('@user', text)
        
        # Keep hashtags but remove # symbol
        text = self.hashtag_pattern.sub(lambda m: m.group(0)[1:], text)
        
        # Remove special characters (keep basic punctuation)
        text = self.special_chars.sub('', text)
        
        # Remove extra whitespace
        text = self.whitespace_pattern.sub(' ', text)
        
        return text.strip()
    
    def _aggressive_clean(self, text: str) -> str:
        """Aggressive cleaning for noise reduction"""
        # Apply standard cleaning first
        text = self._standard_clean(text)
        
        # Remove numbers
        text = self.number_pattern.sub('', text)
        
        # Remove short words (length < 3)
        text = ' '.join([word for word in text.split() if len(word) >= 3])
        
        # Remove stopwords
        text = ' '.join([word for word in text.split() if word not in self.stop_words])
        
        return text.strip()
    
    async def extract_features(self, text: str) -> dict:
        """Extract linguistic features for analysis"""
        features = {
            'length': len(text),
            'word_count': len(text.split()),
            'avg_word_length': np.mean([len(word) for word in text.split()]) if text.split() else 0,
            'caps_ratio': sum(1 for c in text if c.isupper()) / max(len(text), 1),
            'punctuation_count': sum(1 for c in text if c in '!?.,;:'),
            'exclamation_count': text.count('!'),
            'question_count': text.count('?'),
            'digit_count': sum(1 for c in text if c.isdigit()),
            'uppercase_words': sum(1 for word in text.split() if word.isupper()),
            'has_url': bool(self.url_pattern.search(text)),
            'has_email': bool(self.email_pattern.search(text)),
            'has_phone': bool(self.phone_pattern.search(text))
        }
        
        return features


class ImagePreprocessor:
    """
    Preprocesses images for deepfake detection
    """
    
    def __init__(self, target_size: Tuple[int, int] = (224, 224)):
        self.target_size = target_size
        
    async def preprocess(self, image_data: Union[bytes, Image.Image, np.ndarray]) -> dict:
        """Preprocess image for analysis"""
        try:
            # Load image based on input type
            if isinstance(image_data, bytes):
                image = Image.open(io.BytesIO(image_data))
            elif isinstance(image_data, np.ndarray):
                image = Image.fromarray(image_data)
            else:
                image = image_data
            
            # Store original info
            original_size = image.size
            original_mode = image.mode
            
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Resize
            resized_image = image.resize(self.target_size, Image.Resampling.LANCZOS)
            
            # Convert to numpy array for OpenCV operations
            img_array = np.array(resized_image)
            
            # Normalize pixel values (0-1 range)
            normalized = img_array / 255.0
            
            # Extract basic features
            features = await self._extract_basic_features(img_array)
            
            return {
                'processed_image': normalized,
                'image_array': img_array,
                'pil_image': resized_image,
                'metadata': {
                    'original_size': original_size,
                    'original_mode': original_mode,
                    'processed_size': self.target_size,
                    'image_format': image.format
                },
                'features': features
            }
            
        except Exception as e:
            logger.error(f"Image preprocessing error: {str(e)}")
            raise
    
    async def _extract_basic_features(self, image: np.ndarray) -> dict:
        """Extract basic image features"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            
            features = {
                'mean_brightness': float(np.mean(gray)),
                'std_brightness': float(np.std(gray)),
                'mean_rgb': [float(np.mean(image[:, :, c])) for c in range(3)],
                'sharpness': float(cv2.Laplacian(gray, cv2.CV_64F).var())
            }
            
            return features
        except:
            return {}
    
    async def detect_face_regions(self, image: np.ndarray) -> list:
        """Detect face regions in image"""
        try:
            face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.1, 5)
            
            face_regions = []
            for (x, y, w, h) in faces:
                face_region = {
                    'bbox': [int(x), int(y), int(w), int(h)],
                    'area': w * h,
                    'aspect_ratio': w / h if h > 0 else 0
                }
                face_regions.append(face_region)
            
            return face_regions
        except:
            return []


class HTMLPreprocessor:
    """
    Simple HTML content extractor (without BeautifulSoup)
    """
    
    async def preprocess(self, html_content: str) -> dict:
        """Extract text from HTML using regex"""
        try:
            # Remove script and style tags
            html_content = re.sub(r'<script[^>]*>.*?</script>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
            html_content = re.sub(r'<style[^>]*>.*?</style>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
            
            # Remove HTML tags
            text = re.sub(r'<[^>]+>', ' ', html_content)
            
            # Unescape HTML entities
            text = html.unescape(text)
            
            # Remove extra whitespace
            text = re.sub(r'\s+', ' ', text)
            
            # Extract title using regex
            title_match = re.search(r'<title[^>]*>(.*?)</title>', html_content, re.IGNORECASE | re.DOTALL)
            title = title_match.group(1).strip() if title_match else ""
            
            # Extract links
            links = re.findall(r'href=["\'](.*?)["\']', html_content, re.IGNORECASE)
            
            # Extract images
            images = re.findall(r'src=["\'](.*?)["\']', html_content, re.IGNORECASE)
            
            metadata = {
                'title': title,
                'links': links[:10],
                'images': images[:5],
                'word_count': len(text.split())
            }
            
            return {
                'text': text.strip(),
                'title': title,
                'metadata': metadata,
                'html_length': len(html_content)
            }
            
        except Exception as e:
            logger.error(f"HTML preprocessing error: {str(e)}")
            return {'text': '', 'error': str(e)}


# Utility functions
def clean_text_for_hindi(text: str) -> str:
    """Special preprocessing for Hindi/Devanagari text"""
    # Remove common Hindi stopwords
    hindi_stopwords = ['और', 'एक', 'है', 'में', 'को', 'का', 'से', 'की', 'ने', 'पर']
    
    for word in hindi_stopwords:
        text = text.replace(f' {word} ', ' ')
    
    return text.strip()


def normalize_url(url: str) -> str:
    """Normalize URL for analysis"""
    # Remove protocol
    url = re.sub(r'^https?://', '', url)
    
    # Remove www
    url = re.sub(r'^www\.', '', url)
    
    # Remove trailing slashes
    url = url.rstrip('/')
    
    # Convert to lowercase
    url = url.lower()
    
    return url


def extract_domain(url: str) -> str:
    """Extract domain from URL"""
    try:
        parsed = urlparse(url)
        domain = parsed.netloc or parsed.path
        
        # Remove www
        domain = re.sub(r'^www\.', '', domain)
        
        return domain.split('/')[0]
    except:
        return url