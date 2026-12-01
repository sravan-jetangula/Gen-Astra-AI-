"""
Session State Management
Handles session initialization and state persistence
"""

import streamlit as st

def initialize_session():
    """Initialize all session state variables"""
    
    # Authentication state
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    
    if 'phone_number' not in st.session_state:
        st.session_state.phone_number = None
    
    if 'show_auth' not in st.session_state:
        st.session_state.show_auth = False
    
    # Application state
    if 'current_code' not in st.session_state:
        st.session_state.current_code = ""
    
    if 'current_language' not in st.session_state:
        st.session_state.current_language = "python"
    
    if 'current_filename' not in st.session_state:
        st.session_state.current_filename = None
    
    if 'analysis_result' not in st.session_state:
        st.session_state.analysis_result = None
    
    if 'optimized_code' not in st.session_state:
        st.session_state.optimized_code = None
    
    if 'execution_output' not in st.session_state:
        st.session_state.execution_output = None

    if 'pending_execution' not in st.session_state:
        st.session_state.pending_execution = False
    
    # Chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # History sidebar state
    if 'show_history' not in st.session_state:
        st.session_state.show_history = False
    
    # OTP verification state
    if 'otp_sent' not in st.session_state:
        st.session_state.otp_sent = False
    
    if 'verification_id' not in st.session_state:
        st.session_state.verification_id = None

def clear_session():
    """Clear all session state (logout)"""
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    initialize_session()

def update_code(code, language, filename=None):
    """Update current code in session"""
    st.session_state.current_code = code
    st.session_state.current_language = language
    st.session_state.current_filename = filename

def add_chat_message(role, content):
    """Add a message while keeping browser session memory bounded."""
    st.session_state.chat_history.append({
        'role': role,
        'content': str(content)[:8000]
    })
    st.session_state.chat_history = st.session_state.chat_history[-40:]

def clear_chat_history():
    """Clear chat history"""
    st.session_state.chat_history = []
