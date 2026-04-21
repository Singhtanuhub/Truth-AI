"""
Image Analysis Page
Handles image upload and deepfake detection
"""

import streamlit as st
import requests
from PIL import Image
import io
import plotly.graph_objects as go

def image_analysis_page():
    """Image analysis interface"""
    
    st.markdown("""
    <div class="main-header">
        <h1>🖼️ Image Analysis</h1>
        <p>Detect deepfakes, manipulated images, and AI-generated content</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.warning("⚠️ **Beta Feature** - Image analysis is in development. For best results, upload clear images of faces.")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "📤 Upload an image for analysis",
            type=['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'],
            help="Supported formats: JPG, PNG, GIF, BMP, WEBP. Max size: 10MB"
        )
        
        if uploaded_file:
            # Display uploaded image
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_container_width=True)
            
            # Image info
            st.markdown(f"""
            **Image Details:**
            - Format: {image.format}
            - Size: {image.size[0]} x {image.size[1]} pixels
            - Mode: {image.mode}
            """)
    
    with col2:
        if uploaded_file:
            if st.button("🔍 Analyze Image", use_container_width=True, type="primary"):
                with st.spinner("🧠 Analyzing image for deepfakes and manipulations..."):
                    try:
                        # Convert image to bytes
                        img_bytes = io.BytesIO()
                        image.save(img_bytes, format='PNG')
                        img_bytes = img_bytes.getvalue()
                        
                        # Call API
                        response = requests.post(
                            "http://localhost:8000/api/v1/analyze/image",
                            files={"file": img_bytes}
                        )
                        
                        if response.status_code == 200:
                            result = response.json()
                            display_image_results(result, image)
                        else:
                            st.error(f"Analysis failed. Status code: {response.status_code}")
                            
                    except Exception as e:
                        st.error(f"Cannot connect to backend: {e}")
                        st.info("Make sure the backend server is running: python backend/main.py")
        else:
            # Tips section when no image uploaded
            st.markdown("### 📋 How to Use")
            st.info("""
            1. Click 'Browse files' to upload an image
            2. Wait for analysis
            3. Review results
            
            **What we detect:**
            - Face manipulation
            - AI-generated faces
            - Image tampering
            - Inconsistent patterns
            """)
            
            st.markdown("### 🔍 Deepfake Detection Tips")
            st.markdown("""
            **Common deepfake signs:**
            - 🎭 Unnatural blinking patterns
            - 👁️ Mismatched eye reflections
            - 🎨 Inconsistent skin tones
            - 📐 Blurry face boundaries
            - 🎬 Uncanny valley effect
            """)
    
    # Educational section
    with st.expander("📚 Learn About Deepfakes"):
        st.markdown("""
        ### What are Deepfakes?
        
        Deepfakes are synthetic media where a person's likeness is replaced with someone else's using AI.
        
        ### How to Spot Deepfakes:
        
        1. **Look at the eyes** - Inconsistent blinking or reflections
        2. **Check the lighting** - Shadows that don't match
        3. **Examine the edges** - Blurry boundaries around faces
        4. **Watch the audio** - Lip sync mismatches
        5. **Verify the source** - Check if content is from trusted sources
        
        ### In India Context:
        - Political deepfakes during elections
        - Celebrity impersonation scams
        - Fake video messages demanding money
        - Misinformation spread via WhatsApp
        """)

def display_image_results(result: dict, image: Image.Image):
    """Display image analysis results"""
    
    st.markdown("---")
    st.markdown("## 📊 Analysis Results")
    
    is_deepfake = result.get('is_deepfake', False)
    confidence = result.get('confidence_score', 0.5)
    explanation = result.get('explanation', 'No detailed explanation')
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        # Confidence gauge
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=confidence * 100,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Deepfake Confidence", 'font': {'size': 16}},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': "#dc2626" if is_deepfake else "#16a34a"},
                'steps': [
                    {'range': [0, 30], 'color': '#dcfce7'},
                    {'range': [30, 70], 'color': '#fed7aa'},
                    {'range': [70, 100], 'color': '#fee2e2'}
                ]
            }
        ))
        fig.update_layout(height=250)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if is_deepfake:
            st.error(f"""
            ### 🚨 DEEPFAKE DETECTED
            
            **Confidence:** {confidence*100:.1f}%
            
            This image shows signs of AI manipulation.
            """)
        else:
            st.success(f"""
            ### ✅ NO DEEPFAKE DETECTED
            
            **Confidence:** {confidence*100:.1f}%
            
            No clear manipulation signs detected.
            """)
    
    # Detailed explanation
    with st.expander("🔍 Detailed Analysis", expanded=True):
        st.markdown(f"**AI Analysis:** {explanation}")
        
        st.markdown("**Detection Factors:**")
        st.markdown("""
        - Face consistency analysis
        - Noise pattern detection
        - Edge artifact detection
        - Compression analysis
        """)
    
    # Recommendations
    st.markdown("### 💡 Recommendations")
    if is_deepfake:
        st.warning("""
        ⚠️ **This image may be manipulated:**
        1. Do not trust this image without verification
        2. Try to find the original source
        3. Use reverse image search
        4. Report if used for misinformation
        """)
    else:
        st.info("""
        ✅ **While no deepfake was detected:**
        1. Always verify important images from official sources
        2. Be aware that advanced deepfakes may not be detected
        3. Use multiple verification methods for critical content
        """)

def get_deepfake_tips():
    """Get deepfake detection tips"""
    return """
    ### 🔍 Deepfake Detection Checklist
    
    **Visual Inspection:**
    - [ ] Unnatural blinking patterns
    - [ ] Mismatched lip movements
    - [ ] Inconsistent skin texture
    - [ ] Blurry face boundaries
    - [ ] Odd head movements
    
    **Technical Verification:**
    - [ ] Check metadata
    - [ ] Reverse image search
    - [ ] Look for original source
    - [ ] Verify with fact-check tools
    """