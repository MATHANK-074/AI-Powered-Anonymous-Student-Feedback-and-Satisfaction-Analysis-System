# Anonymous Feedback & Satisfaction Tracker

A beginner-friendly full-stack project using:

- **Backend:** FastAPI + SQLAlchemy + SQLite + TextBlob
- **Frontend:** Streamlit

Students can anonymously submit feedback text only. The backend auto-detects sentiment and mood, and the college/client views analytics in a separate dashboard.

---

## 1) Project Structure

```text
mood analysis/
  backend/
    main.py
    database.py
    models.py
    schemas.py
    sentiment.py
    requirements.txt
  frontend/
    app.py
    student_app.py
    client_dashboard.py
    requirements.txt
  README.md
```

---

## 2) Backend Setup (FastAPI)

### Install

```bash
cd backend
pip install -r requirements.txt
```

### Run locally

```bash
uvicorn main:app --reload
```

Backend URL: `http://localhost:8000`

Swagger docs: `http://localhost:8000/docs`

---

## 3) Frontend Setup (Separate Apps)

Open a new terminal:

```bash
cd frontend
pip install -r requirements.txt
```

### Student app (feedback submit)

```bash
streamlit run student_app.py
```

### Client/College dashboard (analytics)

```bash
streamlit run client_dashboard.py
```

---

## 4) API Endpoints

### `POST /confess`
Create feedback entry (student only submits text).

Example body:

```json
{
  "text": "Teaching is good but exam stress is high."
}
```

### `GET /confessions`
Fetch all confessions.

Optional query params:

- `mood=Happy|Sad|Angry|Anxious`
- `sentiment=Positive|Neutral|Negative`
- `department=CSE` (or any text)
- `year=1st Year|2nd Year|3rd Year|4th Year`

### `POST /confessions/{id}/support`
Send support to a confession (increments support count).

### `GET /admin/moderation`
Fetch potentially risky confessions based on sentiment threshold.

Optional query param:

- `threshold` (default `-0.5`)

---

## 5) Sentiment Analysis Logic

Using TextBlob + simple keyword heuristics:

- Sentiment:
  - polarity > 0 => **Positive**
  - polarity = 0 => **Neutral**
  - polarity < 0 => **Negative**
- Mood detection:
  - angry keywords -> **Angry**
  - anxious keywords -> **Anxious**
  - sad keywords -> **Sad**
  - otherwise polarity fallback -> **Happy/Sad/Anxious**

Alert condition:

- If `sentiment_score < -0.5`, frontend shows a warning.
- If count of high-negative confessions is high, frontend shows:
  **"High Stress Detected"**

---

## 6) Streamlit Dashboard Features

- Student app: submit anonymous feedback (text only)
- Student app: optional department + year tagging
- Client dashboard: view table of all feedback
- Filter by mood and sentiment
- Filter by department and year
- Mood distribution bar chart
- Sentiment distribution pie chart
- Feedback trends over time line chart
- Support button (heart)
- CSV report download
- Client login screen before dashboard access
- Key metrics:
  - Total confessions
  - Highly negative confessions
  - Unique anonymous users

---

## 7) Deployment Guide

## Backend (Render / Railway)

Use startup command:

```bash
uvicorn main:app --host 0.0.0.0 --port 10000
```

Set working directory to `backend`.

## Frontend (Streamlit Cloud)

Deploy either:

- student portal from `frontend/student_app.py`
- client dashboard from `frontend/client_dashboard.py`

Set environment variable in Streamlit Cloud:

- `BACKEND_URL=https://your-backend-url`
- `CLIENT_USERNAME=admin`
- `CLIENT_PASSWORD=your-strong-password`

This lets Streamlit talk to your deployed FastAPI API.

---

## 8) Notes

- SQLite is used for development and simple deployment.
- For production scale, switch to PostgreSQL and add authentication/rate-limits.
