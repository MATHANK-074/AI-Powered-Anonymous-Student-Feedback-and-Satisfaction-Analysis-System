"""Sentiment helper utilities."""

from textblob import TextBlob


def analyze_sentiment(text: str) -> tuple[float, str]:
    """
    Analyze text sentiment using TextBlob.
    Returns:
        polarity score in [-1, 1],
        label: Positive / Neutral / Negative
    """
    polarity = TextBlob(text).sentiment.polarity

    if polarity > 0:
        label = "Positive"
    elif polarity < 0:
        label = "Negative"
    else:
        label = "Neutral"

    return polarity, label


def detect_mood(text: str, polarity: float) -> str:
    """
    Detect mood category from feedback text + polarity.
    Heuristic approach for beginner-friendly usage.
    """
    lower_text = text.lower()

    angry_keywords = ["angry", "frustrated", "hate", "annoyed", "irritated", "furious"]
    anxious_keywords = ["anxious", "worried", "nervous", "stress", "stressed", "panic"]
    sad_keywords = ["sad", "upset", "depressed", "lonely", "tired", "hopeless"]

    if any(word in lower_text for word in angry_keywords):
        return "Angry"
    if any(word in lower_text for word in anxious_keywords):
        return "Anxious"
    if any(word in lower_text for word in sad_keywords):
        return "Sad"

    # Fallback based on sentiment polarity
    if polarity >= 0.2:
        return "Happy"
    if polarity <= -0.2:
        return "Sad"
    return "Anxious"
