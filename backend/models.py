"""SQLAlchemy ORM models."""

from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from database import Base


class Confession(Base):
    """Stores an anonymous confession and mood/sentiment details."""

    __tablename__ = "confessions"

    id = Column(Integer, primary_key=True, index=True)
    anonymous_user_id = Column(String(36), nullable=False, index=True)
    text = Column(Text, nullable=False)
    department = Column(String(100), nullable=True, index=True)
    year = Column(String(20), nullable=True, index=True)
    mood = Column(String(20), nullable=False, index=True)
    sentiment_score = Column(Float, nullable=False, index=True)
    sentiment_label = Column(String(20), nullable=False, index=True)
    support_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
