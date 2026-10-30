"""
Public Student Registration Portal View for Streamlit Frontend.
Allows DUET Data Science students to view open events/forms and submit applications.
Enforces client-side validation (regex, image size & Pillow type) before calling backend.
"""

import io
import re
from datetime import datetime
import requests
import streamlit as st
from PIL import Image

from frontend.config import BACKEND_URL


def _display_datetime(value: str, fallback: str) -> str:
    if not value:
        return fallback
    try:
        return datetime.fromisoformat(str(value).replace(" ", "T")).strftime("%d %b %Y, %I:%M %p")
    except ValueError:
        return str(value)


def render_student_portal():
    st.markdown("### 📋 Student Event & Volunteer Registration Portal")
    st.markdown(
        "Welcome to the **Dawood Data Science Society (DDSS)** official registration system. "
        "Students with valid roll numbers may submit."
    )

    # 1. Fetch available forms from backend
    try:
        resp = requests.get(f"{BACKEND_URL}/api/public/forms", timeout=5)
        if resp.status_code == 200:
            forms = resp.json()
        else:
            st.error(f"Failed to fetch forms: {resp.text}")
            return
    except Exception as e:
        st.error(f"Cannot connect to DDSS Backend at {BACKEND_URL}. Ensure FastAPI is running.")
        return

    if not forms:
        st.info("No registration forms have been created yet. Please check back later.")
        return

    # Select Form
    form_options = {
        f"{f.get('form_id')} - {f.get('event_title')} ({f.get('form_type')} Form)": f
        for f in forms
    }
    selected_label = st.selectbox("📌 Select an Event Registration Form:", list(form_options.keys()))
    selected_form = form_options[selected_label]

    is_open = selected_form.get("computed_is_open", False)
    status_msg = selected_form.get("status_message", "")

    # Display Form Header Card
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"#### 🎯 {selected_form.get('event_title')}")
        st.markdown(f"**Form Type:** `{selected_form.get('form_type')}`")
        st.markdown(f"**Description:** {selected_form.get('description')}")
        if selected_form.get("open_time") or selected_form.get("close_time"):
            st.caption(
                f"Schedule: 🕒 Opens: {_display_datetime(selected_form.get('open_time'), 'Immediately')} | "
                f"⌛ Closes: {_display_datetime(selected_form.get('close_time'), 'No deadline')}"
            )
    with col2:
        if is_open:
            st.success("🟢 OPEN FOR REGISTRATION")
        else:
            st.error(f"🔴 CLOSED\n\n_{status_msg}_")

    st.divider()

    if not is_open:
        st.warning(f"⚠️ **This form is currently closed.**\n\nReason: **{status_msg}**\n\nSubmissions are disabled.")
        return

    # Registration Form Fields
    st.markdown(f"#### 📝 Submit Application for: *{selected_form.get('form_type')}*")
    with st.form("student_submission_form", clear_on_submit=False):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Candidate Full Name *", placeholder="e.g. Muhammad Ahmed")
            roll_no = st.text_input("Roll Number *", placeholder="e.g. 25F-DS-052").strip().upper()
        with c2:
            university_email = st.text_input(
                "University Email *",
                placeholder="25f-ds-076@students.duet.edu.pk",
            ).strip().lower()
            phone_no = st.text_input("Pakistani Phone Number *", placeholder="e.g. 03001234567 or +923001234567")
            department = st.text_input("Department *", placeholder="e.g. Data Science").strip()

        st.markdown("##### 🪪 Mandatory Student ID Card Image")
        st.caption("JPG, JPEG, or PNG only · maximum 80 KB.")
        uploaded_file = st.file_uploader(
            "Choose Student ID Card Image",
            type=["jpg", "jpeg", "png"],
            key="id_card_uploader"
        )

        submit_btn = st.form_submit_button("🚀 Submit Application", use_container_width=True)

    if submit_btn:
        # Frontend Validations
        if not name or not roll_no or not university_email or not phone_no or not department or not uploaded_file:
            st.error("❌ Please fill in all required fields and upload your ID card image.")
            return

        if not re.fullmatch(r"\d{2}F-[A-Z]{2,6}-\d{2,3}", roll_no):
            st.error("❌ Please enter a valid complete roll number such as 25F-DS-052.")
            return
        expected_email = f"{roll_no.lower()}@students.duet.edu.pk"
        if not university_email.endswith("@students.duet.edu.pk"):
            st.error("❌ Please enter a valid DUET student email ending with @students.duet.edu.pk.")
            return
        if university_email != expected_email:
            st.error("❌ University Email must match the entered Roll Number.")
            return

        # Name length and letters check
        if len(name.strip()) < 3 or len(name.strip()) > 60:
            st.error("❌ Candidate name must be between 3 and 60 characters.")
            return

        # ID Card File Size Check in Frontend (80 KB = 81,920 bytes)
        file_bytes = uploaded_file.getvalue()
        if len(file_bytes) > 81920:
            st.error("❌ Student ID Card image must not exceed 80 KB.")
            return

        # ID Card Real Image Validation in Frontend using Pillow
        try:
            pil_img = Image.open(io.BytesIO(file_bytes))
            pil_img.verify()
            fmt = (pil_img.format or "").upper()
            if fmt not in ["JPEG", "JPG", "PNG"]:
                st.error(f"❌ Unsupported image format '{fmt}'. Only JPG, JPEG, or PNG allowed.")
                return
        except Exception as e:
            st.error(f"❌ Corrupted or invalid image file: {str(e)}")
            return

        # Send to Backend API
        with st.spinner("Submitting your application to DDSS..."):
            try:
                files = {
                    "id_card_picture": (uploaded_file.name, file_bytes, uploaded_file.type)
                }
                data = {
                    "form_id": selected_form.get("form_id"),
                    "candidate_name": name.strip(),
                    "roll_no": roll_no,
                    "university_email": university_email,
                    "phone_no": phone_no.strip(),
                    "department": department
                }
                api_resp = requests.post(f"{BACKEND_URL}/api/public/submit", data=data, files=files, timeout=10)

                if api_resp.status_code == 200:
                    res_json = api_resp.json()
                    st.balloons()
                    st.success("🎉 Application submitted successfully!")
                    st.markdown(
                        f"""
                        <div style="background-color: #ECFDF5; border: 2px solid #10B981; border-radius: 10px; padding: 20px; margin: 16px 0;">
                            <h3 style="color: #065F46; margin-top: 0;">✅ Registration Confirmed</h3>
                            <p><strong>Reference Number:</strong> <code style="font-size: 18px; color: #1E3A8A; background: #DBEAFE; padding: 2px 8px; border-radius: 4px;">{res_json.get('reference_number')}</code></p>
                            <p><strong>Event:</strong> {res_json.get('event_title')}</p>
                            <p><strong>Candidate Name:</strong> {res_json.get('candidate_name')}</p>
                            <p><strong>Roll Number:</strong> {res_json.get('roll_no')}</p>
                            <p><strong>Status:</strong> <span style="background: #FEF3C7; color: #92400E; padding: 2px 8px; border-radius: 12px; font-weight: 600;">Pending Review</span></p>
                            <hr style="border: none; border-top: 1px solid #D1FAE5; margin: 12px 0;">
                            <p style="font-size: 13px; color: #047857; margin-bottom: 0;">
                                Please save this reference number. Your submission has entered the processing queue in FIFO order for cabinet review.
                            </p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                else:
                    detail = api_resp.json().get("detail", api_resp.text)
                    st.error(f"❌ Submission rejected: {detail}")
            except Exception as e:
                st.error(f"❌ Error communicating with backend: {str(e)}")
