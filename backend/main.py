"""FastAPI entrypoint for Anonymous Confession & Mood Tracker."""

import uuid
from typing import Generator

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import desc, text
from sqlalchemy.orm import Session

import models
import schemas
from database import Base, SessionLocal, engine
from sentiment import analyze_sentiment, detect_mood

# Create all tables on startup (good for local development)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Anonymous Confession & Mood Tracker API", version="1.0.0")

# Allow Streamlit frontend (and local testing tools) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db() -> Generator[Session, None, None]:
    """Provide a SQLAlchemy session for each request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _ensure_sqlite_columns() -> None:
    """
    Lightweight SQLite schema patch for existing local DB files.
    Adds new columns only if they are missing.
    """
    with engine.connect() as connection:
        rows = connection.execute(text("PRAGMA table_info(confessions)")).fetchall()
        existing_columns = {row[1] for row in rows}

        if "department" not in existing_columns:
            connection.execute(text("ALTER TABLE confessions ADD COLUMN department VARCHAR(100)"))
        if "year" not in existing_columns:
            connection.execute(text("ALTER TABLE confessions ADD COLUMN year VARCHAR(20)"))
        connection.commit()


_ensure_sqlite_columns()


@app.get("/")
def health_check() -> dict:
    return {"message": "API is running"}


@app.post("/confess", response_model=schemas.ConfessionResponse)
def create_confession(
    payload: schemas.ConfessionCreate, db: Session = Depends(get_db)
) -> models.Confession:
    """Create a confession, analyze sentiment, and save to DB."""
    sentiment_score, sentiment_label = analyze_sentiment(payload.text)
    detected_mood = detect_mood(payload.text, sentiment_score)

    confession = models.Confession(
        anonymous_user_id=str(uuid.uuid4()),
        text=payload.text.strip(),
        department=(payload.department.strip() if payload.department else None),
        year=(payload.year.strip() if payload.year else None),
        mood=detected_mood,
        sentiment_score=sentiment_score,
        sentiment_label=sentiment_label,
    )
    db.add(confession)
    db.commit()
    db.refresh(confession)
    return confession


@app.get("/confessions", response_model=list[schemas.ConfessionResponse])
def list_confessions(
    db: Session = Depends(get_db),
    mood: str | None = Query(default=None),
    sentiment: str | None = Query(default=None),
    department: str | None = Query(default=None),
    year: str | None = Query(default=None),
) -> list[models.Confession]:
    """Fetch all confessions with optional mood/sentiment filters."""
    query = db.query(models.Confession)

    if mood:
        query = query.filter(models.Confession.mood == mood)
    if sentiment:
        query = query.filter(models.Confession.sentiment_label == sentiment)
    if department:
        query = query.filter(models.Confession.department == department)
    if year:
        query = query.filter(models.Confession.year == year)

    return query.order_by(desc(models.Confession.created_at)).all()


@app.post("/confessions/{confession_id}/support", response_model=schemas.SupportResponse)
def support_confession(confession_id: int, db: Session = Depends(get_db)) -> dict:
    """Increase support count for a confession."""
    confession = db.query(models.Confession).filter(models.Confession.id == confession_id).first()
    if confession is None:
        raise HTTPException(status_code=404, detail="Confession not found")

    confession.support_count += 1
    db.commit()
    db.refresh(confession)

    return {
        "message": "Support sent successfully",
        "confession_id": confession.id,
        "support_count": confession.support_count,
    }


@app.get("/admin/moderation", response_model=list[schemas.ConfessionResponse])
def moderation_feed(
    threshold: float = Query(default=-0.5),
    db: Session = Depends(get_db),
) -> list[models.Confession]:
    """Return highly negative confessions for moderation."""
    return (
        db.query(models.Confession)
        .filter(models.Confession.sentiment_score < threshold)
        .order_by(desc(models.Confession.created_at))
        .all()
    )
