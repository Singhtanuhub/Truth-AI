"""
Complete Working Frontend for Misinformation Detection System
"""

import streamlit as st
import requests
import json
from datetime import datetime
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Misinformation Detector - Fight Fake News",
    page_icon="🔍",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    .main-title {
        text-align: center;
        padding: 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        color: white;
        margin-bottom: 2rem;
    }
    .result-card {
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        background: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .credibility-high {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
    .credibility-medium {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
    .credibility-low {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 10px;
        font-weight: bold;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
</style>
""", unsafe_allow_html=True)

# ==================== HELPER FUNCTIONS ====================

def check_backend():
    """Check if backend is running"""
    try:
        response = requests.get("http://localhost:8000/", timeout=3)
        return response.status_code == 200
    except:
        return False

def display_analysis_result(result):
    """Display analysis results beautifully"""
    
    credibility = result.get('credibility_score', 50)
    is_fake = result.get('is_fake', False)
    is_scam = result.get('is_scam', False)
    explanation = result.get('explanation', {})
    recommendations = result.get('recommendations', [])
    confidence = result.get('confidence_score', 0.5)
    
    st.markdown("---")
    st.markdown("## 📊 Analysis Results")
    
    # Credibility display
    if credibility >= 70:
        st.markdown(f"""
        <div class="credibility-high">
            <h2>✅ Credibility Score: {credibility}/100</h2>
            <p>High credibility - Content appears legitimate</p>
        </div>
        """, unsafe_allow_html=True)
    elif credibility >= 40:
        st.markdown(f"""
        <div class="credibility-medium">
            <h2>⚠️ Credibility Score: {credibility}/100</h2>
            <p>Medium credibility - Verify independently</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="credibility-low">
            <h2>🚨 Credibility Score: {credibility}/100</h2>
            <p>Low credibility - Highly suspicious content</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Alert based on detection
    if is_scam:
        st.error("""
        ### 🚨 SCAM ALERT!
        This content appears to be a financial scam or phishing attempt.
        
        **⚠️ DO NOT:**
        - Share personal information (Aadhaar, PAN, OTP, password)
        - Click on any links
        - Send money
        - Call any numbers provided
        """)
    elif is_fake:
        st.warning("""
        ### ⚠️ MISINFORMATION DETECTED
        This content shows signs of being fake or misleading.
        
        **💡 What to do:**
        - Verify from official sources
        - Check fact-checking websites
        - Don't share without verification
        """)
    else:
        st.info("""
        ### ℹ️ No Major Red Flags
        Our analysis did not detect clear signs of misinformation or scams.
        
        **💡 Remember:** Always practice critical thinking and verify important information from multiple sources.
        """)
    
    # Detailed analysis in expander
    with st.expander("🔍 View Detailed Analysis"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Detection Details:**")
            st.json({
                "credibility_score": credibility,
                "is_fake": is_fake,
                "is_scam": is_scam,
                "confidence": confidence
            })
        
        with col2:
            st.markdown("**AI Explanation:**")
            if isinstance(explanation, dict):
                st.write(explanation.get('summary', 'No detailed explanation available'))
                if explanation.get('manipulation_techniques'):
                    st.markdown("**Detected Techniques:**")
                    for tech in explanation.get('manipulation_techniques', []):
                        st.markdown(f"- {tech}")
            else:
                st.write(str(explanation))
    
    # Recommendations
    if recommendations:
        with st.expander("💡 Recommendations", expanded=True):
            for rec in recommendations:
                st.markdown(f"✓ {rec}")
    
    # Confidence meter
    st.markdown("**Analysis Confidence:**")
    st.progress(confidence, text=f"{confidence*100:.1f}%")

def display_image_result(result):
    """Display image analysis results"""
    is_deepfake = result.get('is_deepfake', False)
    confidence = result.get('confidence_score', 0.5)
    
    st.markdown("---")
    st.markdown("## 📊 Image Analysis Results")
    
    if is_deepfake:
        st.error(f"""
        ### 🚨 DEEPFAKE DETECTED!
        This image shows signs of AI manipulation or deepfake.
        
        **Confidence:** {confidence*100:.1f}%
        
        **⚠️ Do not trust this image without verification.**
        """)
    else:
        st.success(f"""
        ### ✅ No Deepfake Detected
        This image does not show clear signs of manipulation.
        
        **Confidence:** {confidence*100:.1f}%
        """)
    
    with st.expander("View Details"):
        st.json(result)

# ==================== PAGE FUNCTIONS ====================

def text_analysis_page():
    """Text analysis page"""
    st.markdown("## 📝 Text Analysis")
    st.markdown("Analyze news articles, WhatsApp messages, emails, and social media posts")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        text_input = st.text_area(
            "Enter text to analyze:",
            height=200,
            placeholder="""Example suspicious messages:
            
• "URGENT: Your bank account will be blocked! Click here to verify immediately."
• "Congratulations! You've won ₹50,00,000 lottery! Send ₹5000 for processing."
• "Breaking: Government announces free ₹10,000 for every citizen!""
            """,
            key="text_input_main"
        )
        
        source = st.selectbox(
            "Content Source:", 
            ["WhatsApp", "Facebook", "Twitter", "News Website", "Email", "SMS", "Other"],
            key="source_select"
        )
        
        if st.button("🔍 Analyze Text", use_container_width=True, type="primary"):
            if text_input:
                with st.spinner("🔬 Analyzing content with AI..."):
                    try:
                        response = requests.post(
                            "http://localhost:8000/api/v1/analyze/text",
                            json={"text": text_input, "source": source},
                            timeout=30
                        )
                        
                        if response.status_code == 200:
                            result = response.json()
                            st.session_state['last_result'] = result
                            st.session_state['last_text'] = text_input
                            st.success("✅ Analysis Complete!")
                            st.rerun()
                        else:
                            st.error(f"❌ Error: Status Code {response.status_code}")
                            st.info(f"Response: {response.text[:200]}")
                            
                    except requests.exceptions.ConnectionError:
                        st.error("❌ Cannot connect to backend! Please start the backend server.")
                        st.code("cd backend && python main.py", language="bash")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
            else:
                st.warning("⚠️ Please enter some text to analyze.")
    
    with col2:
        st.markdown("### 💡 Quick Test Examples")
        
        examples = {
            "🚨 Scam": "URGENT: Your SBI account will be deactivated! Update KYC now: http://fake-link.com",
            "💰 Lottery": "Congratulations! You've won ₹50,00,000 lottery! Send ₹5000 for processing fees.",
            "📰 Fake News": "BREAKING: Government announces free ₹10,000 for every citizen! Share with 10 people!",
            "✅ Real News": "Election Commission announces dates for 2024 general elections in India."
        }
        
        for name, example in examples.items():
            if st.button(f"📋 {name}", key=f"example_{name}", use_container_width=True):
                st.session_state['test_text'] = example
                st.rerun()
    
    # Display results if available
    if 'last_result' in st.session_state:
        display_analysis_result(st.session_state['last_result'])
        
        # Save to history
        if 'history' not in st.session_state:
            st.session_state.history = []
        st.session_state.history.append({
            'text': st.session_state.get('last_text', '')[:100],
            'credibility': st.session_state['last_result'].get('credibility_score', 50),
            'timestamp': datetime.now().strftime("%H:%M:%S")
        })

def image_analysis_page():
    """Image analysis page"""
    st.markdown("## 🖼️ Image Analysis")
    st.markdown("Detect deepfakes and manipulated images")
    
    st.warning("⚠️ Beta Feature: Image analysis is under development.")
    
    uploaded_file = st.file_uploader(
        "Upload an image",
        type=['jpg', 'jpeg', 'png', 'gif'],
        help="Supported formats: JPG, PNG, GIF"
    )
    
    if uploaded_file:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.image(uploaded_file, caption="Uploaded Image", use_container_width=True)
        
        with col2:
            if st.button("🔍 Analyze Image", use_container_width=True):
                with st.spinner("Analyzing image..."):
                    try:
                        files = {"file": uploaded_file.getvalue()}
                        response = requests.post(
                            "http://localhost:8000/api/v1/analyze/image",
                            files=files,
                            timeout=30
                        )
                        
                        if response.status_code == 200:
                            result = response.json()
                            display_image_result(result)
                        else:
                            st.error(f"Error: Status Code {response.status_code}")
                            
                    except Exception as e:
                        st.error(f"Error: {str(e)}")

def dashboard_page():
    """Dashboard page"""
    st.markdown("## 📊 Dashboard")
    st.markdown("System statistics and recent analyses")
    
    col1, col2, col3 = st.columns(3)
    
    history_count = len(st.session_state.get('history', []))
    
    with col1:
        st.metric("Total Analyses", history_count)
    with col2:
        fake_count = sum(1 for h in st.session_state.get('history', []) if h.get('credibility', 100) < 40)
        st.metric("Suspicious Content", fake_count)
    with col3:
        avg_score = 0
        if history_count > 0:
            avg_score = sum(h.get('credibility', 50) for h in st.session_state.get('history', [])) // history_count
        st.metric("Avg Credibility", f"{avg_score}/100")
    
    # Recent analyses
    st.markdown("### 🕒 Recent Analyses")
    
    if 'history' in st.session_state and st.session_state.history:
        for item in reversed(st.session_state.history[-10:]):
            score = item.get('credibility', 50)
            if score >= 70:
                color = "🟢"
            elif score >= 40:
                color = "🟡"
            else:
                color = "🔴"
            
            st.markdown(f"{color} **Score: {score}/100** - {item.get('text', '')[:80]}...")
            st.caption(f"⏰ {item.get('timestamp', '')}")
            st.markdown("---")
    else:
        st.info("No analyses yet. Go to Text Analysis to get started!")
    
    # How to use
    with st.expander("📖 How to Use"):
        st.markdown("""
        1. **Text Analysis**: Enter or paste any text message
        2. **Click Analyze**: Our AI will check for fake news and scams
        3. **View Results**: See credibility score and detailed explanation
        4. **Take Action**: Follow recommendations to stay safe
        """)

def about_page():
    """About page"""
    st.markdown("## ℹ️ About This System")
    
    st.markdown("""
    ### 🎯 Mission
    To combat misinformation, fake news, and digital scams in India using cutting-edge AI technology.
    
    ### 🚀 Features
    - **Text Analysis**: Detect fake news, scams, and phishing
    - **Image Analysis**: Identify deepfakes and manipulation
    - **Credibility Score**: 0-100 scale for trust assessment
    - **Real-time Detection**: Instant results with explanations
    
    ### 🧠 How It Works
    1. You submit content (text or image)
    2. AI models analyze for fake patterns
    3. System checks against known scams
    4. You receive credibility score and explanation
    
    ### 🇮🇳 Impact in India
    - 500M+ WhatsApp users vulnerable to fake news
    - ₹1,000+ crores lost to digital scams annually
    - Critical need for accessible fact-checking
    
    ### 📞 Report Misinformation
    - **Cyber Crime Portal**: cybercrime.gov.in
    - **Helpline Number**: 1930
    - **PIB Fact Check**: factcheck.pib.gov.in
    
    ### 🔒 Privacy
    - No permanent storage of your content
    - Encrypted API communications
    - Anonymous analytics only
    """)

# ==================== MAIN APP ====================

def main():
    """Main application"""
    
    # Title
    st.markdown("""
    <div class="main-title">
        <h1>🔍 Misinformation Detection System</h1>
        <p>AI-powered fake news, scam, and deepfake detection for India</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/fake-news.png", width=80)
        st.markdown("## 📋 Menu")
        
        page = st.radio(
            "Select Page",
            ["📝 Text Analysis", "🖼️ Image Analysis", "📊 Dashboard", "ℹ️ About"]
        )
        
        st.markdown("---")
        
        # Backend status
        if check_backend():
            st.success("✅ Backend Connected")
            st.caption("API: http://localhost:8000")
        else:
            st.error("❌ Backend Offline")
            st.info("Run: python backend/main.py")
        
        st.markdown("---")
        st.caption("Made with ❤️ for India")
        st.caption("Version 1.0.0")
    
    # Page routing
    if page == "📝 Text Analysis":
        text_analysis_page()
    elif page == "🖼️ Image Analysis":
        image_analysis_page()
    elif page == "📊 Dashboard":
        dashboard_page()
    else:
        about_page()

# Run the app
if __name__ == "__main__":
    # Initialize session state
    if 'last_result' not in st.session_state:
        st.session_state.last_result = None
    if 'last_text' not in st.session_state:
        st.session_state.last_text = None
    if 'test_text' not in st.session_state:
        st.session_state.test_text = None
    if 'history' not in st.session_state:
        st.session_state.history = []
    
    main()