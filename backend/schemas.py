"""Pydantic schemas for request/response validation."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

MoodType = Literal["Happy", "Sad", "Angry", "Anxious"]
SentimentType = Literal["Positive", "Neutral", "Negative"]


class ConfessionCreate(BaseModel):
    text: str = Field(..., min_length=3, max_length=1500)
    department: str | None = Field(default=None, max_length=100)
    year: str | None = Field(default=None, max_length=20)


class ConfessionResponse(BaseModel):
    id: int
    anonymous_user_id: str
    text: str
    department: str | None
    year: str | None
    mood: MoodType
    sentiment_score: float
    sentiment_label: SentimentType
    support_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class SupportResponse(BaseModel):
    message: str
    confession_id: int
    support_count: int
