"""
Configuration file for the Misinformation Detection System
Loads environment variables and configuration settings
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY", "")
    GOOGLE_FACT_CHECK_API_KEY = os.getenv("GOOGLE_FACT_CHECK_API_KEY", "")
    TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
    TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER", "")
    
    # Database
    MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    DATABASE_NAME = "misinformation_db"
    
    # Model settings
    TEXT_MODEL = "facebook/bart-large-mnli"  # Zero-shot classification
    IMAGE_MODEL = "dalle-mini/dalle-mini"     # Deepfake detection
    SCAM_MODEL = "mrm8488/bert-tiny-finetuned-sms-spam"
    
    # API Settings
    API_VERSION = "v1"
    API_TITLE = "Misinformation Detection API"
    API_DESCRIPTION = "AI-powered system to detect fake news, scams, and deepfakes"
    
    # Thresholds
    FAKE_THRESHOLD = 0.7  # Probability threshold for fake content
    CREDIBILITY_WEIGHTS = {
        "fact_check": 0.4,
        "nlp_score": 0.3,
        "source_credibility": 0.2,
        "visual_score": 0.1
    }

config = Config()