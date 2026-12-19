"""
Gen Astra AI - Main Application Entry Point
AI-powered code review workbench.
"""
import sys
from pathlib import Path

import streamlit as st

# Streamlit requires page configuration before other Streamlit UI operations.
st.set_page_config(
    page_title="Gen Astra AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={},
)

sys.path.insert(0, str(Path(__file__).parent))

from auth.local_auth import check_authentication, sync_authentication_state
from pages import dashboard, landing
from utils.session import initialize_session


def load_css():
    css_file = Path(__file__).parent / "static" / "css" / "styles.css"
    if css_file.exists():
        st.markdown(f"<style>{css_file.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def main():
    initialize_session()
    load_css()
    sync_authentication_state()
    if st.session_state.get("authenticated", False):
        dashboard.show()
    elif st.session_state.get("show_auth", False):
        check_authentication()
    else:
        landing.show()


if __name__ == "__main__":
    main()
