"""
Gen Astra AI - Main Application Entry Point
Production-ready AI-powered Code Review SaaS Platform
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from auth.firebase_auth import check_authentication, sync_authentication_state
from pages import landing, dashboard
from utils.session import initialize_session

# Page configuration
st.set_page_config(
    page_title="Gen Astra AI - AI Code Review Platform",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load custom CSS
def load_css():
    """Load custom CSS for professional UI"""
    css_file = Path(__file__).parent / "static" / "css" / "styles.css"
    if css_file.exists():
        with open(css_file) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def main():
    """Main application controller"""
    
    # Initialize session state FIRST
    initialize_session()
    sync_authentication_state()
    
    # Load custom styles
    load_css()
    
    # Route based on authentication status - NO blank page
    if st.session_state.get('authenticated', False):
        # User is logged in - show dashboard
        dashboard.show()
    elif st.session_state.get('show_auth', False):
        # User clicked "Get Started" - show auth
        check_authentication()
    else:
        # Default - show landing page (FIRST screen)
        landing.show()

if __name__ == "__main__":
    main()
