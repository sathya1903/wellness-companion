"""End-to-end inference: load model → predict mood → recommend → log."""

import joblib
import numpy as np

from src.config import MODEL_PATH
from src.recommender import recommend
from src.database import init_db, log_entry


def _load_model():
    """Load the saved sklearn pipeline from disk (cached after first call)."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"No model found at {MODEL_PATH}. Run `python -m src.train` first."
        )
    return joblib.load(MODEL_PATH)


_MODEL = None


def predict_mood(text: str) -> tuple[str, float]:
    """Return (mood_label, confidence) for a journal entry string.

    Uses predict_proba when available (Logistic Regression), falls back to
    decision_function magnitude for models like LinearSVC.
    """
    global _MODEL
    if _MODEL is None:
        _MODEL = _load_model()

    clf = _MODEL  # Pipeline object
    label = clf.predict([text])[0]

    if hasattr(clf, "predict_proba"):
        proba = clf.predict_proba([text])[0]
        confidence = float(proba.max())
    else:
        scores = clf.decision_function([text])[0]
        # Softmax approximation for confidence
        exp_s = np.exp(scores - scores.max())
        confidence = float(exp_s.max() / exp_s.sum())

    return label, confidence


def analyse(text: str, n_recs: int = 2) -> dict:
    """Full pipeline: predict → recommend → log to DB → return structured result."""
    init_db()
    mood, confidence = predict_mood(text)
    recs = recommend(mood, confidence, n=n_recs)
    primary_rec = recs[0]["name"] if recs else "None"
    log_entry(text, mood, confidence, primary_rec)

    return {
        "mood":        mood,
        "confidence":  round(confidence, 3),
        "recommendations": recs,
    }
