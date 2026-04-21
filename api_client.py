# frontend/utils/api_client.py
"""
API Client for backend communication
"""

import requests
import json
from typing import Dict, Optional, Any
import streamlit as st

class APIClient:
    """Client for interacting with the backend API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api/v1"
        
    def analyze_text(self, text: str, source: str = None) -> Optional[Dict]:
        """Analyze text content"""
        try:
            response = requests.post(
                f"{self.api_url}/analyze/text",
                json={"text": text, "source": source},
                timeout=30
            )
            
            print(f"Response Status: {response.status_code}")  # Debug
            print(f"Response Text: {response.text[:200]}")  # Debug
            
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"API Error: Status code {response.status_code}")
                st.info("Backend might not be responding properly. Check if backend is running.")
                return None
                
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to backend! Make sure it's running on port 8000")
            st.info("Run: cd backend && python main.py")
            return None
        except requests.exceptions.Timeout:
            st.error("⏰ Request timeout. Please try again")
            return None
        except Exception as e:
            st.error(f"❌ Unexpected error: {e}")
            return None
    
    def analyze_image(self, image_bytes: bytes) -> Optional[Dict]:
        """Analyze image content"""
        try:
            response = requests.post(
                f"{self.api_url}/analyze/image",
                files={"file": image_bytes},
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"API Error: Status code {response.status_code}")
                return None
                
        except Exception as e:
            st.error(f"Error: {e}")
            return None
    
    def check_health(self) -> bool:
        """Check if backend is healthy"""
        try:
            response = requests.get(f"{self.base_url}/", timeout=5)
            return response.status_code == 200
        except:
            return False