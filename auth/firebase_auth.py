"""Authentication boundary for the Streamlit prototype.

The previous OTP implementation fabricated verification IDs and accepted any
six-digit value. Firebase Admin credentials alone cannot verify browser phone
OTPs. This module removes the misleading flow and gates local demo access.
Production must integrate a real Firebase/OIDC client and verify signed tokens.
"""
import os
import uuid
import streamlit as st

def check_authentication():
    st.markdown("<h1 style='text-align:center'>Sign in</h1>", unsafe_allow_html=True)
    st.info("Production authentication is not configured. This server will not simulate OTP verification.")
    if os.getenv("GENASTRA_DEMO_AUTH", "false").lower() == "true":
        st.warning("Development demo mode is enabled. Do not use with real user data.")
        if st.button("Continue in local demo mode", use_container_width=True):
            st.session_state.authenticated = True
            st.session_state.user_id = "demo-" + uuid.uuid4().hex
            st.session_state.phone_number = "Local demo account"
            st.rerun()
    else:
        st.caption("For local UI testing only, set GENASTRA_DEMO_AUTH=true. Disable it in production.")
