"""Client-facing frontend: college analytics dashboard."""

from collections import Counter
from datetime import datetime
import os

import matplotlib.pyplot as plt
import pandas as pd
import requests
import streamlit as st

API_BASE_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
CLIENT_USERNAME = os.getenv("CLIENT_USERNAME", "admin")
CLIENT_PASSWORD = os.getenv("CLIENT_PASSWORD", "admin123")
MOODS = ["Happy", "Sad", "Angry", "Anxious"]
SENTIMENTS = ["Positive", "Neutral", "Negative"]
HIGH_STRESS_THRESHOLD = 3
YEARS = ["1st Year", "2nd Year", "3rd Year", "4th Year"]


def fetch_feedback(
    mood_filter: str | None = None,
    sentiment_filter: str | None = None,
    department_filter: str | None = None,
    year_filter: str | None = None,
) -> list[dict]:
    params: dict[str, str] = {}
    if mood_filter and mood_filter != "All":
        params["mood"] = mood_filter
    if sentiment_filter and sentiment_filter != "All":
        params["sentiment"] = sentiment_filter
    if department_filter and department_filter != "All":
        params["department"] = department_filter
    if year_filter and year_filter != "All":
        params["year"] = year_filter

    response = requests.get(f"{API_BASE_URL}/confessions", params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def send_support(confession_id: int) -> dict:
    response = requests.post(f"{API_BASE_URL}/confessions/{confession_id}/support", timeout=10)
    response.raise_for_status()
    return response.json()


st.set_page_config(page_title="College Feedback Analytics", layout="wide")
st.title("College Feedback Analytics Dashboard")
st.caption("Understand student satisfaction using AI-based sentiment and mood detection.")

if "client_logged_in" not in st.session_state:
    st.session_state.client_logged_in = False

if not st.session_state.client_logged_in:
    with st.form("client_login_form", clear_on_submit=False):
        st.subheader("Client Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        login_clicked = st.form_submit_button("Login")

        if login_clicked:
            if username == CLIENT_USERNAME and password == CLIENT_PASSWORD:
                st.session_state.client_logged_in = True
                st.success("Login successful. Please reload once if needed.")
                st.rerun()
            else:
                st.error("Invalid username or password.")
    st.stop()

if st.button("Logout"):
    st.session_state.client_logged_in = False
    st.rerun()

col1, col2, col3, col4 = st.columns(4)
with col1:
    mood_filter = st.selectbox("Filter by detected mood", ["All"] + MOODS, index=0)
with col2:
    sentiment_filter = st.selectbox("Filter by sentiment", ["All"] + SENTIMENTS, index=0)
with col3:
    department_filter = st.text_input("Filter by department", placeholder="e.g., CSE")
with col4:
    year_filter = st.selectbox("Filter by year", ["All"] + YEARS, index=0)

try:
    feedback_items = fetch_feedback(
        mood_filter=mood_filter,
        sentiment_filter=sentiment_filter,
        department_filter=department_filter.strip() if department_filter else None,
        year_filter=year_filter,
    )
except requests.RequestException as exc:
    st.error(f"Could not load dashboard data. Error: {exc}")
    st.stop()

if not feedback_items:
    st.info("No feedback records available yet.")
    st.stop()

df = pd.DataFrame(feedback_items)
df["created_at"] = pd.to_datetime(df["created_at"])

total_feedback = len(df)
highly_negative_count = int((df["sentiment_score"] < -0.5).sum())
unique_students = df["anonymous_user_id"].nunique()

m1, m2, m3 = st.columns(3)
m1.metric("Total Feedback", total_feedback)
m2.metric("Highly Negative Feedback", highly_negative_count)
m3.metric("Anonymous Student IDs", unique_students)

if highly_negative_count >= HIGH_STRESS_THRESHOLD:
    st.error("High Stress Detected: many strongly negative feedback entries.")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Detected Mood Distribution")
    mood_counts = df["mood"].value_counts().reindex(MOODS, fill_value=0)
    st.bar_chart(mood_counts)

with chart_col2:
    st.subheader("Sentiment Distribution")
    sentiment_counts = Counter(df["sentiment_label"])
    fig, ax = plt.subplots()
    ax.pie(
        list(sentiment_counts.values()),
        labels=list(sentiment_counts.keys()),
        autopct="%1.1f%%",
        startangle=90,
    )
    ax.axis("equal")
    st.pyplot(fig)

st.subheader("Latest Feedback Entries")
latest_df = df.sort_values("created_at", ascending=False).copy()
latest_df["created_at"] = latest_df["created_at"].dt.strftime("%Y-%m-%d %H:%M")
st.dataframe(
    latest_df[
        [
            "id",
            "anonymous_user_id",
            "department",
            "year",
            "text",
            "mood",
            "sentiment_score",
            "sentiment_label",
            "support_count",
            "created_at",
        ]
    ],
    use_container_width=True,
)

csv_data = latest_df.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download CSV Report",
    data=csv_data,
    file_name="feedback_report.csv",
    mime="text/csv",
)

st.subheader("Send Support ❤️")
support_id = st.number_input("Feedback ID", min_value=1, step=1)
if st.button("Send Support"):
    try:
        result = send_support(int(support_id))
        st.success(
            f"Support sent to feedback #{result['confession_id']}. "
            f"Total supports: {result['support_count']}"
        )
    except requests.RequestException as exc:
        st.error(f"Could not send support. Error: {exc}")

st.caption(f"Backend URL: {API_BASE_URL} | Last refreshed: {datetime.now().strftime('%H:%M:%S')}")
