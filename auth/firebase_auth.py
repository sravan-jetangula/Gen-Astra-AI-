"""Authentication boundary using Streamlit's OIDC integration.

Configure a real OIDC provider in .streamlit/secrets.toml for deployment.
Local demo identity is available only when GENASTRA_DEMO_AUTH=true.
"""
import os
import uuid
import streamlit as st


def _sync_oidc_identity() -> bool:
    """Copy the verified Streamlit OIDC subject into application session state."""
    user = getattr(st, "user", None)
    if not user or not getattr(user, "is_logged_in", False):
        return False
    subject = getattr(user, "sub", None)
    if not subject:
        return False
    st.session_state.authenticated = True
    st.session_state.user_id = "oidc:" + str(subject)
    st.session_state.phone_number = (
        getattr(user, "email", None)
        or getattr(user, "name", None)
        or "Authenticated user"
    )
    return True


def sync_authentication_state() -> bool:
    """Synchronize OIDC identity on every rerun and clear expired OIDC sessions."""
    if _sync_oidc_identity():
        return True
    current_id = st.session_state.get("user_id")
    if isinstance(current_id, str) and current_id.startswith("oidc:"):
        st.session_state.authenticated = False
        st.session_state.user_id = None
        st.session_state.phone_number = None
    return False


def check_authentication():
    """Render OIDC login or explicitly gated local demo access."""
    if sync_authentication_state():
        st.rerun()
        return

    st.markdown("<h1 style='text-align:center'>Sign in to Gen Astra AI</h1>", unsafe_allow_html=True)
    st.info("Sign in with your organization's configured OpenID Connect identity provider.")

    demo_enabled = os.getenv("GENASTRA_DEMO_AUTH", "false").strip().lower() == "true"
    if demo_enabled:
        st.warning("Local demo authentication is enabled. Do not use real or sensitive data.")
        if st.button("Continue in local demo mode", use_container_width=True):
            st.session_state.authenticated = True
            st.session_state.user_id = "demo:" + uuid.uuid4().hex
            st.session_state.phone_number = "Local demo account"
            st.rerun()
        return

    st.caption(
        "OIDC is not configured yet. Add the provider settings to "
        ".streamlit/secrets.toml and configure the matching redirect URI."
    )
    if st.button("Sign in with OIDC", use_container_width=True):
        try:
            st.login()
        except Exception:
            st.error("OIDC sign-in is unavailable. Check the provider configuration and redirect URI.")
