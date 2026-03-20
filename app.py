import streamlit as st
import json
from pathlib import Path
from datetime import datetime
import uuid
import time

st.set_page_config("Excuse Absence App", layout="wide", initial_sidebar_state="expanded")

# -----------------------------
# Session State
# -----------------------------
if "page" not in st.session_state:
    st.session_state["page"] = "dashboard"

if "selected_request_index" not in st.session_state:
    st.session_state["selected_request_index"] = None

# -----------------------------
# Load Data
# -----------------------------
json_path_requests = Path("requests.json")

if json_path_requests.exists():
    with open(json_path_requests, "r") as f:
        requests = json.load(f)
else:
    requests = []

# -----------------------------
# Sidebar Navigation
# -----------------------------
with st.sidebar:
    if st.button("Excuse Absence Dashboard", key="dashboard_btn", type="primary", use_container_width=True):
        st.session_state["page"] = "dashboard"
        st.rerun()

    if st.button("Excuse Absence Request", key="request_btn", type="primary", use_container_width=True):
        st.session_state["page"] = "request"
        st.rerun()

# -----------------------------
# Dashboard Page
# -----------------------------
if st.session_state["page"] == "dashboard":

    col1, col2, col3 = st.columns([2, 3, 2])
    with col2:
        st.header("Excuse Absences")

    st.divider()

    col1, col2, col3 = st.columns([3, 1, 1])

    with col1:
        st.markdown("### Excused Absences")

    with col2:
        with st.container(border=True):
            col1_a, col1_b = st.columns(2)
            with col1_a:
                st.markdown("Count")
            with col1_b:
                st.markdown(f"## {len(requests)}")

    with col3:
        with st.container(border=True):
            col1_a, col1_b = st.columns(2)
            with col1_a:
                st.markdown("Pending")
            with col1_b:
                pending = 0
                for request in requests:
                    if request["status"].strip().lower() == "pending":
                        pending += 1
                st.markdown(f"## {pending}")

    # Search
    with st.container(border=True):
        col1, col2 = st.columns([4, 2])
        with col1:
            search_item = st.text_input("Search by student Email", key="search_txt_by_email")

        with col2:
            status_filter = st.selectbox(
                "Status",
                ["All", "Pending", "Approved", "Cancelled"],
                key="status_filter_selectbox"
            )

    # Filter logic
    filtered_requests = requests

    if search_item:
        filtered_requests = [
            r for r in filtered_requests
            if search_item.lower() in r["student_email"].lower()
        ]

    if status_filter != "All":
        filtered_requests = [
            r for r in filtered_requests
            if r["status"] == status_filter
        ]

    # Table + Selection
    col1, col2 = st.columns([4, 2])

    with col1:
        if len(filtered_requests) > 0:
            event = st.dataframe(
                filtered_requests,
                on_select="rerun",
                selection_mode="single-row"
            )

            if event.selection.rows:
                selected_index = event.selection.rows[0]
                st.session_state["selected_request_index"] = selected_index
        else:
            st.warning("No matching records.")

    # Details Panel
    with col2:
        with st.container(border=True):
            st.markdown("### Request Details")

            if st.session_state["selected_request_index"] is not None:
                if st.session_state["selected_request_index"] < len(filtered_requests):

                    selected_request = filtered_requests[st.session_state["selected_request_index"]]

                    st.markdown(f"**Status:** {selected_request['status']}")
                    st.markdown(f"**Student Email:** {selected_request['student_email']}")
                    st.markdown(f"**Absence Date:** {selected_request['absence_date']}")
                    st.markdown(f"**Submit Date:** {selected_request['submitted_timestamp']}")
                    st.markdown(f"**Excuse Type:** {selected_request['excuse_type']}")
                    st.markdown(f"**Explanation:** {selected_request['explanation']}")

                    # Only allow update if Pending
                    if selected_request["status"].lower() == "pending":

                        decision = st.radio(
                            "Decision",
                            ["Approved", "Cancelled"],
                            key="decision_radio"
                        )

                        if st.button("Record Decision", key="record_decision_btn", type="primary", use_container_width=True):

                            for request in requests:
                                if request["request_id"] == selected_request["request_id"]:
                                    request["status"] = decision
                                    break

                            with open(json_path_requests, "w") as f:
                                json.dump(requests, f, indent=4)

                            st.success("Information recorded.")
                            time.sleep(1)
                            st.rerun()

# -----------------------------
# Request Page
# -----------------------------
elif st.session_state["page"] == "request":

    st.header("Excuse Request")
    st.markdown("This page is being developed.")

    with st.form("request_form"):

        student_email = st.text_input("Student Email", key="student_email_input")

        absence_date = st.date_input("Select Absence Date", key="absence_date_input")
        date_str = absence_date.strftime("%Y-%m-%d")

        excuse_type = st.selectbox(
            "Excuse Type",
            ["Medical", "University Competitions", "Other"],
            key="excuse_type_selectbox"
        )

        explanation = st.text_area(
            "Student Explanation / Reason",
            key="explanation_textarea"
        )

        instructor_note = st.text_area(
            "Instructor Note",
            key="instructor_note_textarea"
        )

        if st.form_submit_button("Submit Request"):

            new_request = {
                "request_id": str(uuid.uuid4())[:8],
                "status": "Pending",
                "course_id": "011101",
                "student_email": student_email,
                "absence_date": date_str,
                "submitted_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "excuse_type": excuse_type,
                "explanation": explanation,
                "instructor_note": instructor_note
            }

            requests.append(new_request)

            with open(json_path_requests, "w") as f:
                json.dump(requests, f, indent=4)

            st.success("Request submitted.")
            st.session_state["page"] = "dashboard"
            st.rerun()