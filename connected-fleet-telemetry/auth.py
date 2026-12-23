import hashlib, hmac, os
from database.db import get_connection

def _hash(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return salt.hex() + "$" + digest.hex()

def _verify(password, stored):
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 200_000).hex()
        return hmac.compare_digest(candidate, digest_hex)
    except Exception:
        return False

def register_user(username, email, password, confirm):
    username = username.strip()
    if len(username) < 3: return False, "Username must contain at least 3 characters."
    if len(password) < 8: return False, "Password must contain at least 8 characters."
    if password != confirm: return False, "Passwords do not match."
    try:
        with get_connection() as conn:
            conn.execute("INSERT INTO users(username,email,password_hash) VALUES(?,?,?)",
                         (username, email.strip(), _hash(password)))
        return True, "Account created."
    except Exception:
        return False, "That username is already registered."

def login(username, password):
    with get_connection() as conn:
        row = conn.execute("SELECT id,username,email,password_hash FROM users WHERE username=?",
                           (username.strip(),)).fetchone()
    if row and _verify(password, row["password_hash"]):
        return {"id": row["id"], "username": row["username"], "email": row["email"]}
    return None

def logout():
    import streamlit as st
    st.session_state.user = None
def current_user():
    import streamlit as st
    return st.session_state.get("user")