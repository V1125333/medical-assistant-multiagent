import sys
import os
import json
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from graph.workflow import analysis_app, booking_app  # noqa: E402

load_dotenv()

AVAILABILITY_FILE = Path("data/doctor_availability.json")

st.set_page_config(page_title="Medical Assistant", layout="wide")

if "report_path" not in st.session_state:
    st.session_state.report_path = None
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = {}
if "doctors" not in st.session_state:
    st.session_state.doctors = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.title("Medical Assistant using Multi-Agent System")

st.write(
    "Disclaimer: This application does not provide medical diagnosis or treatment advice. "
    "It only helps summarize reports and assist with doctor appointment workflow."
)

def save_upload_to_temp(uploaded_file) -> str:
    suffix = os.path.splitext(uploaded_file.name)[1].lower()
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    tmp.write(uploaded_file.getbuffer())
    tmp.flush()
    tmp.close()
    return tmp.name

def load_availability() -> dict:
    try:
        if AVAILABILITY_FILE.exists():
            return json.loads(AVAILABILITY_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}

def run_analysis_graph(state: dict) -> dict:
    result = analysis_app.invoke(state)
    return result if isinstance(result, dict) else {}

def run_booking_graph(state: dict) -> dict:
    result = booking_app.invoke(state)
    return result if isinstance(result, dict) else {}

left, right = st.columns([1, 1])

with left:
    st.subheader("Patient and Report")

    uploaded = st.file_uploader(
        "Upload medical report", type=["pdf", "png", "jpg", "jpeg", "txt"]
    )
    location = st.text_input("City", value="Bangalore")
    patient_name = st.text_input("Patient name", value="")
    analyze_clicked = st.button("Analyze report")

with right:
    st.subheader("Appointment")
    doctors = st.session_state.doctors or []
    doctor_labels = []
    doctor_lookup = {}

    for d in doctors:
        label = (
            f"{d.get('name','')} | {d.get('department','')} | "
            f"{d.get('hospital','')} | {d.get('city','')}"
        )
        doctor_labels.append(label)
        doctor_lookup[label] = d

    selected_label = st.selectbox("Select doctor", [""] + doctor_labels)
    selected_doctor = doctor_lookup.get(selected_label)

    availability = load_availability()
    available_dates = []
    available_times = []
    selected_date = None
    selected_time = None

    if selected_doctor:
        doc_id = selected_doctor.get("doctor_id")
        doc_avail = availability.get(doc_id, {})
        available_dates = sorted(list(doc_avail.keys()))
        if available_dates:
            selected_date = st.selectbox("Available date", available_dates)
            available_times = doc_avail.get(selected_date, [])
        else:
            st.warning("No available slots found for this doctor.")

    if selected_doctor and available_dates:
        if available_times:
            selected_time = st.selectbox("Available time", available_times)
        else:
            st.warning("No available times for the selected date.")

    book_clicked = st.button("Book appointment")

st.divider()

if analyze_clicked:
    if not uploaded:
        st.error("Please upload a report file.")
    else:
        st.session_state.report_path = save_upload_to_temp(uploaded)
        base_state = {
            "report_file": st.session_state.report_path,
            "location": (location or "").strip(),   # keep as string
            "patient_name": (patient_name or "").strip(),
            "chat_history": [],
        }

        result = run_analysis_graph(base_state)
        st.session_state.analysis_result = result
        st.session_state.doctors = result.get("doctors") or []
        st.session_state.chat_history = result.get("chat_history") or []

        st.session_state.chat_history.append(
            f"DEBUG: department={result.get('department')} location={base_state.get('location')} doctors={len(st.session_state.doctors)}"
        )
        st.success("Analysis completed.")
        st.rerun()

if book_clicked:
    if not st.session_state.report_path:
        st.error("Please analyze the report first.")
    elif not selected_doctor:
        st.error("Please select a doctor.")
    elif not selected_date or not selected_time:
        st.error("Please choose an available date and time.")
    else:
        base_state = {
            "report_file": st.session_state.report_path,
            "location": location.strip() if location else None,
            "patient_name": patient_name.strip() if patient_name else None,
            "chat_history": [],
            "selected_doctor": selected_doctor,
            "appointment_date": selected_date,
            "appointment_time": selected_time,
        }

        result = run_booking_graph(base_state)

        if result.get("appointment"):
            st.session_state.analysis_result = {**st.session_state.analysis_result, **result}
            st.session_state.chat_history = result.get("chat_history") or st.session_state.chat_history
            st.success("Appointment booked.")
            st.rerun()
        else:
            st.error("Appointment booking failed. Please try a different time slot.")


res = st.session_state.analysis_result or {}
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Medical Analysis Result")
    if res.get("summary") or res.get("severity") or res.get("department"):
        st.write(f"Summary: {res.get('summary', '')}")
        st.write(f"Severity: {res.get('severity', '')}")
        st.write(f"Department: {res.get('department', '')}")
    else:
        st.write("No analysis yet.")

with col2:
    st.subheader("Booking and Notification")
    appt = res.get("appointment")
    if appt:
        d = appt.get("doctor", {})
        st.write(f"Appointment ID: {appt.get('appointment_id', '')}")
        st.write(f"Doctor: {d.get('name', '')}")
        st.write(f"Hospital: {d.get('hospital', '')}")
        st.write(f"City: {d.get('city', '')}")
        st.write(f"Date: {appt.get('date', '')}")
        st.write(f"Time: {appt.get('time', '')}")
        st.write(f"Notification status: {res.get('notification_status', '')}")
    else:
        st.write("No appointment yet.")

st.divider()
st.subheader("Workflow Messages")

history = st.session_state.chat_history or []
if history:
    for msg in history:
        st.write(msg)
else:
    st.write("No messages yet.")