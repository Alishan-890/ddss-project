"""
Main Streamlit Application Entrypoint for DDSS.
Coordinates page navigation, branding, user authentication state,
and delegates rendering to modular views.
"""

import requests
import streamlit as st
from PIL import Image

from frontend.config import BACKEND_URL
from frontend.ui_components import apply_custom_theme, render_header, render_sidebar
from frontend.student_view import render_student_portal
from frontend.admin_view import render_admin_dashboard
from frontend.cabinet_view import render_cabinet_dashboard

st.set_page_config(
    page_title="DDSS - Dawood Data Science Society",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_custom_theme()
render_header()
render_sidebar()

# Session State Initialization
if "user" not in st.session_state:
    st.session_state["user"] = None
if "token" not in st.session_state:
    st.session_state["token"] = None


# Check user login status
user = st.session_state.get("user")

if not user:
    # Public Mode: Student Portal & Login Tabs
    portal_tab, login_tab = st.tabs(["📋 Student Registration Portal", "🔐 Cabinet & Admin Login"])

    with portal_tab:
        render_student_portal()

    with login_tab:
        st.subheader("🔐 Dawood Data Science Society - Portal Sign In")
        st.caption("Authorized access for Society Admin and Cabinet Executive Members.")

        with st.form("login_form"):
            username = st.text_input("Username", placeholder="e.g. admin or president").strip().lower()
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            login_submitted = st.form_submit_button("Sign In to Portal", use_container_width=True)

        if login_submitted:
            if not username or not password:
                st.error("Please enter both username and password.")
            else:
                try:
                    payload = {"username": username, "password": password}
                    res = requests.post(f"{BACKEND_URL}/api/auth/login", json=payload, timeout=5)
                    if res.status_code == 200:
                        login_data = res.json()
                        st.session_state["token"] = login_data.get("token")
                        st.session_state["user"] = login_data
                        st.success(f"Welcome back, {login_data.get('full_name')}!")
                        st.rerun()
                    else:
                        err_detail = res.json().get("detail", "Invalid credentials")
                        st.error(f"Authentication failed: {err_detail}")
                except Exception as e:
                    st.error(f"Cannot connect to backend server at {BACKEND_URL}: {str(e)}")

        # Default Demo Credentials Expander
        with st.expander("🔑 View Default System Credentials (For Teacher & Evaluation Rechecking)", expanded=False):
            st.markdown(
                """
                | Role | Username | Default Password | Portfolio / Title |
                | :--- | :--- | :--- | :--- |
                | **Admin** | `admin` | `AdminPassword@123` | System Administrator |
                | **Cabinet** | `president` | `President@123` | President |
                | **Cabinet** | `vp` | `VicePres@123` | Vice President |
                | **Cabinet** | `gensec` | `GenSec@123` | General Secretary |
                | **Cabinet** | `treasurer` | `Treasurer@123` | Treasurer |
                | **Cabinet** | `eventmgr` | `EventMgr@123` | Event Manager |
                | **Cabinet** | `mediahead` | `MediaHead@123` | Media Head |
                | **Cabinet** | `techhead` | `TechHead@123` | Technical Head |
                | **Cabinet** | `mktghead` | `MktgHead@123` | Marketing Head |
                | **Cabinet** | `dischead` | `DiscHead@123` | Discipline Head |
                """
            )

else:
    # Logged In Mode
    user_role = user.get("role")

    if user_role == "admin":
        nav_mode = st.radio(
            "Navigation Mode:",
            ["👑 Admin Dashboard", "📋 Student Portal (Preview)"],
            horizontal=True
        )
        if nav_mode == "👑 Admin Dashboard":
            render_admin_dashboard()
        else:
            render_student_portal()

    elif user_role == "cabinet":
        nav_mode = st.radio(
            "Navigation Mode:",
            ["🎖️ Cabinet Member Dashboard", "📋 Student Portal (Preview)"],
            horizontal=True
        )
        if nav_mode == "🎖️ Cabinet Member Dashboard":
            render_cabinet_dashboard()
        else:
            render_student_portal()
    else:
        st.error("Unknown user role.")
