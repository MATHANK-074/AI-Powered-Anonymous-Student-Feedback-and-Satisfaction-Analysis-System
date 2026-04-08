"""Landing page describing separate Streamlit frontends."""

import streamlit as st

st.set_page_config(page_title="Feedback System", layout="centered")
st.title("Anonymous Feedback System")
st.markdown(
    """
Use separate apps for each role:

- **Student app** (submit feedback only): run `streamlit run student_app.py`
- **Client/College dashboard** (analytics): run `streamlit run client_dashboard.py`
"""
)
