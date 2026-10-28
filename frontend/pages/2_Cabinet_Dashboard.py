"""
Standalone Cabinet Member Dashboard Page for Streamlit.
"""

import streamlit as st
from frontend.ui_components import apply_custom_theme, render_header, render_sidebar
from frontend.cabinet_view import render_cabinet_dashboard

st.set_page_config(
    page_title="DDSS - Cabinet Dashboard",
    page_icon="🎖️",
    layout="wide"
)

apply_custom_theme()
render_header()
render_sidebar()

user = st.session_state.get("user")
if not user:
    st.warning("⚠️ Access Restricted. Please log in from the main portal with your Cabinet credentials.")
elif user.get("role") not in ["cabinet", "admin"]:
    st.error("⛔ Access Denied: This dashboard is reserved for Society Cabinet Members.")
else:
    render_cabinet_dashboard()
