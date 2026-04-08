"""Student-facing frontend: submit anonymous feedback only."""

import os

import requests
import streamlit as st

API_BASE_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
DEPARTMENTS = ["CSE", "ECE", "EEE", "MECH", "CIVIL", "BBA", "BSC"]
YEARS = ["1st Year", "2nd Year", "3rd Year", "4th Year"]

st.set_page_config(page_title="Student Feedback Portal", layout="centered")
st.title("Student Feedback Portal")
st.caption("Submit feedback anonymously. No login required.")

feedback_text = st.text_area(
    "Your feedback",
    placeholder="Share your experience, suggestions, or issues...",
    height=200,
)
department = st.selectbox("Department", DEPARTMENTS, index=0)
year = st.selectbox("Year", YEARS, index=0)

if st.button("Submit Feedback", type="primary"):
    if not feedback_text.strip():
        st.warning("Please enter feedback before submitting.")
    else:
        try:
            response = requests.post(
                f"{API_BASE_URL}/confess",
                json={
                    "text": feedback_text.strip(),
                    "department": department,
                    "year": year,
                },
                timeout=10,
            )
            response.raise_for_status()
            created = response.json()
            st.success("Thank you! Your feedback was submitted anonymously.")
            st.info(
                "Detected by AI -> "
                f"Sentiment: {created['sentiment_label']} "
                f"(score: {created['sentiment_score']:.2f}), "
                f"Mood: {created['mood']}"
            )
            if created["sentiment_score"] < -0.5:
                st.warning("Support note: your feedback sounds highly negative.")
        except requests.RequestException as exc:
            st.error(f"Could not submit feedback. Error: {exc}")
