"""Central config — all paths, seeds, and shared params live here."""

from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────
ROOT_DIR   = Path(__file__).resolve().parent.parent
DATA_DIR   = ROOT_DIR / "data"
MODELS_DIR = ROOT_DIR / "models"
REPORTS_DIR = ROOT_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

DATASET_PATH   = DATA_DIR / "journal_entries.csv"
MODEL_PATH     = MODELS_DIR / "best_model.joblib"
METRICS_PATH   = REPORTS_DIR / "metrics.json"
DB_PATH        = DATA_DIR / "journal_log.db"

# ── Reproducibility ────────────────────────────────────────────────────────
RANDOM_SEED = 42

# ── Classes ────────────────────────────────────────────────────────────────
MOODS = ["anxious", "sad", "stressed", "angry", "lonely", "calm", "grateful", "joyful"]

# ── TF-IDF params (shared by training and inference) ──────────────────────
TFIDF_PARAMS = {
    "ngram_range": (1, 2),
    "min_df": 2,
    "sublinear_tf": True,
    "max_features": 20_000,
}

# ── Train / test split ─────────────────────────────────────────────────────
TEST_SIZE = 0.20
