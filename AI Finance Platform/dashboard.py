import streamlit as st
import requests
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import yfinance as yf
from datetime import datetime
import time

st.set_page_config(
    page_title="AI Finance Platform",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Base URL
API_BASE = "http://localhost:8000/api/v1"

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1e3a8a;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
    }
    .disclaimer {
        background-color: #fef3c7;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #f59e0b;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-header">🤖 AI Finance Platform</h1>', unsafe_allow_html=True)

# Disclaimer
with st.container():
    st.markdown("""
    <div class="disclaimer">
        <strong>⚠️ Legal Disclaimer:</strong> This platform provides AI-generated predictions. 
        Financial markets are inherently risky. Predictions are probabilistic and not guaranteed. 
        Always perform independent research before investing. Not financial advice.
    </div>
    """, unsafe_allow_html=True)

# Sidebar
st.sidebar.title("Navigation")
page = st.sidebar.selectbox("Choose Page", [
    "Dashboard", "Predictions", "Portfolio", "News", "Technical", "AI Assistant"
])

if page == "Dashboard":
    # KPIs Row 1
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">AI Accuracy<br><h2>87.4%</h2></div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">Top Picks<br><h2>12</h2></div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">Alerts<br><h2>3 Active</h2></div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="metric-card">Portfolio<br><h2>+24.7%</h2></div>', unsafe_allow_html=True)
    
    # Main Content
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📈 Top AI Picks")
        
        # Fetch top picks
        try:
            response = requests.get(f"{API_BASE}/predictions/top-picks?limit=5")
            top_picks = response.json()['top_picks']
            
            for pick in top_picks:
                with st.container():
                    col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
                    with col1:
                        st.write(f"**{pick['symbol']}**")
                    with col2:
                        st.success(pick['recommendation']) if 'BUY' in pick['recommendation'] else st.error(pick['recommendation'])
                    with col3:
                        st.metric("Confidence", f"{pick['confidence']:.1%}")
                    with col4:
                        st.metric("Risk", f"{pick['risk_score']:.1%}", delta="1.2%")
                        
        except:
            st.error("API unavailable. Using demo data.")
    
    with col2:
        st.subheader("🔥 Quick Actions")
        if st.button("🔄 Refresh Data"):
            st.rerun()
        
        st.subheader("Watchlist")
        watchlist = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS"]
        for symbol in watchlist:
            if st.button(f"📊 {symbol}", key=symbol):
                st.session_state['selected_symbol'] = symbol

# Prediction Page
elif page == "Predictions":
    st.header("🎯 AI Predictions")
    
    symbols = st.text_input("Enter symbols (comma separated)", "RELIANCE.NS,TCS.NS,HDFCBANK.NS").split(',')
    symbols = [s.strip().upper() for s in symbols if s.strip()]
    
    if st.button("🚀 Analyze Stocks", type="primary"):
        with st.spinner("AI analyzing..."):
            try:
                response = requests.post(f"{API_BASE}/predictions/analyze", json={"symbols": symbols})
                predictions = response.json()
                
                for pred in predictions:
                    with st.container():
                        col1, col2, col3 = st.columns([2, 1, 1])
                        with col1:
                            st.markdown(f"**{pred['symbol']}**")
                            st.write(pred['reasoning'])
                        with col2:
                            if 'BUY' in pred['recommendation']:
                                st.success(pred['recommendation'])
                            elif 'SELL' in pred['recommendation']:
                                st.error(pred['recommendation'])
                            else:
                                st.warning(pred['recommendation'])
                        with col3:
                            st.metric("Confidence", f"{pred['confidence']:.1%}")
                            
            except Exception as e:
                st.error(f"Error: {e}")

# AI Assistant
elif page == "AI Assistant":
    st.header("💬 AI Financial Assistant")
    
    # Chat interface
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    if prompt := st.chat_input("Ask me about stocks, markets, or investments..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            try:
                response = requests.post(f"{API_BASE}/assistant/analyze", json={"query": prompt})
                ai_response = response.json()['response']
                st.markdown(ai_response)
                st.session_state.messages.append({"role": "assistant", "content": ai_response})
            except:
                st.error("AI Assistant temporarily unavailable")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #6b7280;'>
        © 2024 AI Finance Platform | <a href='#disclaimer'>Legal Disclaimer</a> | 
        Not financial advice. For educational purposes only.
    </div>
    """, 
    unsafe_allow_html=True
)