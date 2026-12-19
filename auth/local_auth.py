"""Local email/password authentication for Gen Astra AI.

Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes, never as plaintext.
The SQLite adapter is intended for a single-instance deployment. Use a managed
identity provider and shared database before running multiple app replicas.
"""
from __future__ import annotations

import hashlib
from contextlib import contextmanager
import hmac
import re
import secrets
import sqlite3
import time
import uuid
from pathlib import Path

import streamlit as st

_ITERATIONS = 310_000
_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
_DB_PATH = Path.home() / ".gen_astra_ai" / "users.db"


def _connect():
    _DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(_DB_PATH), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            created_at INTEGER NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS login_attempts (
            email TEXT NOT NULL,
            attempted_at INTEGER NOT NULL
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_login_attempts_email_time ON login_attempts(email, attempted_at)")
    conn.commit()
    return conn


@contextmanager
def _database():
    conn = _connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _hash_password(password: str, salt: bytes | None = None) -> tuple[str, str]:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _ITERATIONS)
    return digest.hex(), salt.hex()


def _valid_email(email: str) -> bool:
    return bool(_EMAIL_RE.fullmatch(email.strip())) and len(email) <= 254


def create_account(name: str, email: str, password: str) -> tuple[bool, str]:
    name, email = name.strip(), email.strip().lower()
    if len(name) < 2 or len(name) > 80:
        return False, "Enter a name between 2 and 80 characters."
    if not _valid_email(email):
        return False, "Enter a valid email address."
    if len(password) < 10 or len(password) > 128:
        return False, "Password must contain 10–128 characters."
    password_hash, salt = _hash_password(password)
    try:
        with _database() as conn:
            conn.execute(
                "INSERT INTO users(id, name, email, password_hash, password_salt, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (uuid.uuid4().hex, name, email, password_hash, salt, int(time.time())),
            )
        return True, "Account created. You can now sign in."
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."
    except sqlite3.Error:
        return False, "Account creation failed. Please try again."


def authenticate(email: str, password: str) -> tuple[dict | None, str]:
    email = email.strip().lower()
    if not _valid_email(email) or not password:
        return None, "Enter a valid email and password."
    now = int(time.time())
    try:
        with _database() as conn:
            conn.execute("DELETE FROM login_attempts WHERE attempted_at < ?", (now - 900,))
            attempts = conn.execute(
                "SELECT COUNT(*) FROM login_attempts WHERE email = ? AND attempted_at >= ?",
                (email, now - 900),
            ).fetchone()[0]
            if attempts >= 5:
                return None, "Too many sign-in attempts. Please wait 15 minutes and try again."
            row = conn.execute(
                "SELECT id, name, email, password_hash, password_salt FROM users WHERE email = ?",
                (email,),
            ).fetchone()
            if row:
                candidate, _ = _hash_password(password, bytes.fromhex(row["password_salt"]))
                valid = hmac.compare_digest(candidate, row["password_hash"])
            else:
                # Perform a hash even for unknown accounts to reduce timing differences.
                _hash_password(password, b"genastra-dummy-salt")
                valid = False
            if not valid:
                conn.execute("INSERT INTO login_attempts(email, attempted_at) VALUES (?, ?)", (email, now))
                conn.commit()
                return None, "Email or password is incorrect."
            conn.execute("DELETE FROM login_attempts WHERE email = ?", (email,))
            return {"id": row["id"], "name": row["name"], "email": row["email"]}, ""
    except sqlite3.Error:
        return None, "Sign-in is temporarily unavailable. Please try again."


def sync_authentication_state() -> bool:
    return bool(st.session_state.get("authenticated") and st.session_state.get("user_id"))


def check_authentication():
    """Render a clean email/password sign-in and account-creation screen."""
    st.markdown(
        "<div class='auth-shell'><div class='auth-brand'>✦ Gen Astra AI</div>"
        "<h1>Welcome back</h1><p>Sign in to continue to your workspace.</p></div>",
        unsafe_allow_html=True,
    )
    sign_in, sign_up = st.tabs(["Sign in", "Create account"])
    with sign_in:
        with st.form("sign_in_form", clear_on_submit=False):
            email = st.text_input("Email address", placeholder="you@example.com", key="login_email")
            password = st.text_input("Password", type="password", placeholder="Enter your password", key="login_password")
            submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
        if submitted:
            user, error = authenticate(email, password)
            if user:
                st.session_state.authenticated = True
                st.session_state.user_id = user["id"]
                st.session_state.user_name = user["name"]
                st.session_state.user_email = user["email"]
                st.session_state.phone_number = user["email"]
                st.session_state.show_auth = False
                st.rerun()
            st.error(error)
    with sign_up:
        with st.form("create_account_form", clear_on_submit=True):
            name = st.text_input("Full name", placeholder="Your name", key="signup_name")
            new_email = st.text_input("Email address", placeholder="you@example.com", key="signup_email")
            new_password = st.text_input("Create password", type="password", help="Use at least 10 characters.", key="signup_password")
            confirm = st.text_input("Confirm password", type="password", key="signup_confirm")
            submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)
        if submitted:
            if new_password != confirm:
                st.error("The passwords do not match.")
            else:
                ok, message = create_account(name, new_email, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)
    st.caption("Your password is stored as a salted hash. Never share your password with anyone.")
