"""
Analytics Dashboard Page
Shows statistics and trends
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

def dashboard_page():
    """Analytics dashboard interface"""
    
    st.markdown("""
    <div class="main-header">
        <h1>📊 Analytics Dashboard</h1>
        <p>Real-time statistics and trends for misinformation detection</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Generate sample data (replace with real API calls)
    stats = generate_sample_stats()
    
    # Stats row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="stat-card" style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #667eea, #764ba2); border-radius: 10px; color: white;">
            <div style="font-size: 2rem; font-weight: bold;">{stats['total_analyses']}</div>
            <div>Total Analyses</div>
            <div style="font-size: 0.8rem; margin-top: 0.5rem;">📊 All time</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="stat-card" style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #ef4444, #dc2626); border-radius: 10px; color: white;">
            <div style="font-size: 2rem; font-weight: bold;">{stats['fake_count']}</div>
            <div>Fake Content</div>
            <div style="font-size: 0.8rem; margin-top: 0.5rem;">🚨 Detected</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="stat-card" style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #f59e0b, #ea580c); border-radius: 10px; color: white;">
            <div style="font-size: 2rem; font-weight: bold;">{stats['scam_count']}</div>
            <div>Scams Detected</div>
            <div style="font-size: 0.8rem; margin-top: 0.5rem;">💰 Financial</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="stat-card" style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #10b981, #059669); border-radius: 10px; color: white;">
            <div style="font-size: 2rem; font-weight: bold;">{stats['avg_credibility']}%</div>
            <div>Avg Credibility</div>
            <div style="font-size: 0.8rem; margin-top: 0.5rem;">📈 Score</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Charts row
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Detection Trends (Last 7 Days)")
        
        # Sample trend data
        dates = [(datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]
        fake_trends = [random.randint(5, 20) for _ in range(7)]
        scam_trends = [random.randint(2, 10) for _ in range(7)]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=dates, y=fake_trends, name="Fake News", mode='lines+markers'))
        fig.add_trace(go.Scatter(x=dates, y=scam_trends, name="Scams", mode='lines+markers'))
        fig.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🥧 Content Type Distribution")
        
        content_types = ['Text', 'Images', 'Videos', 'URLs']
        counts = [stats['text_count'], stats['image_count'], stats['video_count'], stats['url_count']]
        
        fig = px.pie(values=counts, names=content_types, title="Analyzed Content")
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Second row of charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🚨 Top Scam Types")
        
        scam_data = pd.DataFrame({
            'Scam Type': ['KYC Scam', 'Lottery Scam', 'Bank Fraud', 'Investment', 'Job Scam'],
            'Count': [45, 32, 28, 19, 15]
        })
        
        fig = px.bar(scam_data, x='Scam Type', y='Count', color='Count', 
                     color_continuous_scale='Reds')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🎭 Manipulation Techniques")
        
        techniques = pd.DataFrame({
            'Technique': ['Emotional', 'Urgency', 'Clickbait', 'Fear', 'Authority'],
            'Frequency': [78, 65, 52, 48, 35]
        })
        
        fig = px.bar(techniques, x='Technique', y='Frequency', color='Frequency',
                     color_continuous_scale='Blues')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Recent analyses table
    st.subheader("🕒 Recent Analyses")
    
    if 'history' in st.session_state and st.session_state.history:
        history_df = pd.DataFrame(st.session_state.history[::-1])
        
        # Color coding for credibility
        def color_credibility(val):
            if val >= 70:
                return 'color: #10b981'
            elif val >= 40:
                return 'color: #f59e0b'
            else:
                return 'color: #ef4444'
        
        st.dataframe(
            history_df,
            use_container_width=True,
            column_config={
                "text": "Content Preview",
                "credibility": st.column_config.ProgressColumn(
                    "Credibility",
                    format="%d%%",
                    min_value=0,
                    max_value=100
                ),
                "is_fake": "Fake?",
                "is_scam": "Scam?",
                "timestamp": "Time"
            },
            hide_index=True
        )
    else:
        st.info("No analyses yet. Go to Text Analysis to get started!")
    
    # Export section
    st.markdown("---")
    st.subheader("📥 Export Data")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("📊 Export as CSV", use_container_width=True):
            if 'history' in st.session_state and st.session_state.history:
                df = pd.DataFrame(st.session_state.history)
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"misinformation_report_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
            else:
                st.warning("No data to export")
    
    with col2:
        if st.button("📈 Export as JSON", use_container_width=True):
            if 'history' in st.session_state and st.session_state.history:
                import json
                json_str = json.dumps(st.session_state.history, indent=2)
                st.download_button(
                    label="Download JSON",
                    data=json_str,
                    file_name=f"misinformation_data_{datetime.now().strftime('%Y%m%d')}.json",
                    mime="application/json"
                )
            else:
                st.warning("No data to export")

def generate_sample_stats():
    """Generate sample statistics (replace with real API call)"""
    return {
        'total_analyses': 1234,
        'fake_count': 456,
        'scam_count': 89,
        'avg_credibility': 67,
        'text_count': 890,
        'image_count': 234,
        'video_count': 78,
        'url_count': 32
    }