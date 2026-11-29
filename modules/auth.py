
import sqlite3
import hashlib
import secrets
import hmac
import re
import streamlit as st

from pathlib import Path
from contextlib import closing

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "storage" / "users.db"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


# Create users database
def init_users_db():

    with closing(sqlite3.connect(DB_PATH)) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()


# Secure password hashing
def hash_password(password):

    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        600000
    ).hex()

    return salt + ":" + hashed


# Verify password
def verify_password(password, stored_password):

    salt, saved_hash = stored_password.split(":", 1)

    new_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        600000
    ).hex()

    return hmac.compare_digest(
        new_hash, saved_hash
    )


# Register new user
def register_user(name, email, password):

    name = name.strip()
    email = email.strip().lower()

    if not name or len(name) > 100:
        return False, "Enter a valid name."

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ):
        return False, "Enter a valid email."

    if not 8 <= len(password) <= 128:
        return False, "Use 8 to 128 password characters."

    try:

        with closing(sqlite3.connect(DB_PATH)) as conn:

            conn.execute("""
                INSERT INTO users
                (name, email, password)
                VALUES (?, ?, ?)
            """, (
                name,
                email,
                hash_password(password)
            ))

            conn.commit()

        return True, "Account created successfully."

    except sqlite3.IntegrityError:

        return False, "Email already registered."


# Authenticate user
def authenticate_user(email, password):

    if len(password) > 128:
        return None

    with closing(sqlite3.connect(DB_PATH)) as conn:

        user = conn.execute("""
            SELECT id, name, email, password
            FROM users
            WHERE email = ?
        """, (
            email.strip().lower(),
        )).fetchone()

    if user and verify_password(password, user[3]):

        return {
            "id": user[0],
            "name": user[1],
            "email": user[2]
        }

    return None


# Login and registration interface
def show_login():

    left, right = st.columns([1.2, 1])

    with left:

        image_path = (
            BASE_DIR / "assets" / "background.jpg"
        )

        if image_path.exists():
            st.image(str(image_path))

        st.title("EstateAI")

        st.subheader(
            "Find the value of your dream home"
        )

        st.write(
            "Smart property valuation using "
            "machine learning and location analysis."
        )

    with right:

        st.title("Welcome")

        login_tab, register_tab = st.tabs([
            "Login", "Register"
        ])

        with login_tab:

            with st.form("login_form"):

                email = st.text_input(
                    "Email address"
                )

                password = st.text_input(
                    "Password",
                    type="password"
                )

                login = st.form_submit_button(
                    "Sign In"
                )

            if login:

                user = authenticate_user(
                    email, password
                )

                if user:

                    st.session_state.clear()
                    st.session_state["user"] = user
                    st.rerun()

                else:

                    st.error(
                        "Invalid email or password."
                    )

        with register_tab:

            with st.form("register_form"):

                name = st.text_input(
                    "Full Name"
                )

                email = st.text_input(
                    "Email"
                )

                password = st.text_input(
                    "Create Password",
                    type="password"
                )

                confirm = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                register = st.form_submit_button(
                    "Create Account"
                )

            if register:

                if password != confirm:

                    st.error(
                        "Passwords do not match."
                    )

                else:

                    success, message = register_user(
                        name, email, password
                    )

                    if success:
                        st.success(message)
                        st.info(
                            "Open Login tab to sign in."
                        )
                    else:
                        st.error(message)


# Logout
def logout():

    st.session_state.clear()
