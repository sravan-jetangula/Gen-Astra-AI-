"""
Landing Page
Welcome page with branding and call-to-action
"""

import streamlit as st

def show():
    """Display landing page"""
    
    # Hero Section
    st.markdown("""
    <div class="landing-hero fade-in">
        <h1>🚀 Gen Astra AI</h1>
        <p>AI-Powered Code Review Workbench</p>
        <p style="font-size: 1.1rem; margin-top: 20px;">
            Explain, review, optimize and safely preview code with AI
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Feature Cards
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="feature-card fade-in">
            <h3>📝 Code Analysis</h3>
            <p>Upload your code and get instant AI-powered analysis of intent, structure, and complexity.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card fade-in">
            <h3>🔍 Error Detection</h3>
            <p>Identify syntax, logical, and runtime errors with clear explanations and fixes.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-card fade-in">
            <h3>⚡ Code Optimization</h3>
            <p>Get optimized versions of your code following best practices and performance improvements.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Additional Features
    col4, col5, col6 = st.columns(3)
    
    with col4:
        st.markdown("""
        <div class="feature-card fade-in">
            <h3>🤖 AI Chatbot</h3>
            <p>Ask questions about your code and get intelligent, context-aware responses.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        st.markdown("""
        <div class="feature-card fade-in">
            <h3>▶️ Code Execution</h3>
            <p>Preview supported code in an isolated Docker container when the sandbox is configured.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col6:
        st.markdown("""
        <div class="feature-card fade-in">
            <h3>📄 PDF Reports</h3>
            <p>Download professional code review reports for documentation and sharing.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Language agnostic - no restrictions shown
    st.markdown("<br>", unsafe_allow_html=True)
    
    # CTA Button
    col_left, col_center, col_right = st.columns([1, 2, 1])
    
    with col_center:
        if st.button("🚀 Get Started", use_container_width=True, type="primary"):
            st.session_state.show_auth = True
            st.rerun()
    
    # Footer
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; color: #a8a8a8; font-size: 0.9rem;">
        <p>Developer workflow for code understanding and review</p>
        <p>Groq AI • OIDC sign-in • Isolated Docker execution • PDF reports</p>
    </div>
    """, unsafe_allow_html=True)
