"""
About Page
Information about the system
"""

import streamlit as st

def about_page():
    """About page content"""
    
    st.markdown("""
    <div class="main-header">
        <h1>ℹ️ About This System</h1>
        <p>AI-powered misinformation detection for India</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Mission section
    st.markdown("## 🎯 Our Mission")
    st.markdown("""
    To combat misinformation, fake news, and digital scams in India using cutting-edge AI technology, 
    making fact-checking accessible to every citizen.
    """)
    
    # Features section
    st.markdown("## 🚀 Features")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### Detection Capabilities
        - 📝 **Text Analysis** - Fake news, scams, phishing
        - 🖼️ **Image Analysis** - Deepfakes, manipulation
        - 🎥 **Video Analysis** - AI-generated content
        - 🔗 **URL Analysis** - Malicious links
        
        ### Analysis Features
        - 🤖 **AI-Powered** - Advanced machine learning
        - 📊 **Credibility Score** - 0-100 scale
        - 💡 **Explanations** - Why content is flagged
        - 📱 **WhatsApp Bot** - Easy access
        """)
    
    with col2:
        st.markdown("""
        ### For India
        - 🇮🇳 **Indian Context** - Local scam patterns
        - 🗣️ **Language Support** - English, Hindi, Hinglish
        - 📞 **Cyber Crime Integration** - Report directly
        - 🎯 **Regional Focus** - India-specific threats
        
        ### Privacy & Security
        - 🔒 **No Permanent Storage**
        - 🛡️ **Encrypted Communications**
        - 📊 **Anonymous Analytics**
        - ✅ **Transparent Processing**
        """)
    
    # How it works
    st.markdown("## 🧠 How It Works")
    
    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea, #764ba2); padding: 2rem; border-radius: 10px; color: white; margin: 1rem 0;">
        <div style="display: flex; justify-content: space-around; text-align: center;">
            <div>
                <div style="font-size: 2rem;">1️⃣</div>
                <div>Input</div>
                <small>Text/Image/Video</small>
            </div>
            <div style="font-size: 2rem;">→</div>
            <div>
                <div style="font-size: 2rem;">2️⃣</div>
                <div>Process</div>
                <small>AI Analysis</small>
            </div>
            <div style="font-size: 2rem;">→</div>
            <div>
                <div style="font-size: 2rem;">3️⃣</div>
                <div>Detect</div>
                <small>Fake/Scam</small>
            </div>
            <div style="font-size: 2rem;">→</div>
            <div>
                <div style="font-size: 2rem;">4️⃣</div>
                <div>Explain</div>
                <small>Why & How</small>
            </div>
            <div style="font-size: 2rem;">→</div>
            <div>
                <div style="font-size: 2rem;">5️⃣</div>
                <div>Score</div>
                <small>0-100 Credibility</small>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Impact in India
    st.markdown("## 🇮🇳 Impact in India")
    
    impact_col1, impact_col2, impact_col3, impact_col4 = st.columns(4)
    
    with impact_col1:
        st.metric("WhatsApp Users", "500M+", "Vulnerable to fake news")
    with impact_col2:
        st.metric("Annual Scam Losses", "₹1,000+ Cr", "Financial fraud")
    with impact_col3:
        st.metric("Deepfake Incidents", "+300%", "Year over year")
    with impact_col4:
        st.metric("Fact-Check Requests", "10K+/day", "Growing demand")
    
    # Technology stack
    st.markdown("## 🛠️ Technology Stack")
    
    tech_col1, tech_col2, tech_col3 = st.columns(3)
    
    with tech_col1:
        st.markdown("""
        **Backend**
        - FastAPI
        - LangGraph
        - Transformers
        - MongoDB
        """)
    
    with tech_col2:
        st.markdown("""
        **Frontend**
        - Streamlit
        - Plotly
        - Pandas
        - Custom CSS
        """)
    
    with tech_col3:
        st.markdown("""
        **AI/ML**
        - BART (NLP)
        - Vision Transformers
        - Scam Detection
        - Fact-Check APIs
        """)
    
    # Resources
    st.markdown("## 📚 Resources & Helplines")
    
    st.markdown("""
    ### Official Resources
    - 🚨 **Cyber Crime Portal**: [cybercrime.gov.in](https://cybercrime.gov.in)
    - ✅ **PIB Fact Check**: [factcheck.pib.gov.in](https://factcheck.pib.gov.in)
    - 📞 **Cyber Helpline**: 1930 (Toll-free)
    
    ### Fact-Checking Organizations
    - [Alt News](https://www.altnews.in/)
    - [Boom Live](https://www.boomlive.in/)
    - [Fact Crescendo](https://factcrescendo.com/)
    - [NewsMobile](https://newsmobile.in/fact-check/)
    
    ### WhatsApp Fact-Checking Bots
    - **PIB Fact Check**: +91-8799711259
    - **Alt News**: +91-7600044165
    """)
    
    # Team and contact
    st.markdown("---")
    st.markdown("## 👥 About the Developer")
    
    st.markdown("""
    This system was developed as part of an initiative to combat misinformation in India using 
    cutting-edge AI technology. The goal is to make fact-checking accessible, fast, and reliable 
    for every citizen.
    
    **Contact & Support:**
    - 📧 Email: support@misinformation-detector.in
    - 🐦 Twitter: @MisinfoDetector
    - 💬 Telegram: t.me/misinfo_detector
    
    **Version:** 1.0.0
    **Last Updated:** January 2024
    """)
    
    # Footer
    st.markdown("""
    <div class="footer" style="text-align: center; padding: 2rem; margin-top: 2rem; background: #f8f9fa; border-radius: 10px;">
        <p>Made with ❤️ for Digital India</p>
        <p>© 2024 Misinformation Detection System | All Rights Reserved</p>
    </div>
    """, unsafe_allow_html=True)