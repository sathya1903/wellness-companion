"""Load, clean, engineer features, and split the journal dataset."""

import re
import pandas as pd
from sklearn.model_selection import train_test_split

from src.config import DATASET_PATH, RANDOM_SEED, TEST_SIZE


def clean_text(text: str) -> str:
    """Lowercase, strip punctuation/digits, collapse whitespace."""
    text = text.lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def load_dataset() -> pd.DataFrame:
    """Return the CSV with cleaned text and length feature columns added."""
    df = pd.read_csv(DATASET_PATH)
    df["clean_text"]  = df["text"].apply(clean_text)
    df["word_count"]  = df["text"].str.split().str.len()
    df["char_count"]  = df["text"].str.len()
    return df


def split(df: pd.DataFrame):
    """Stratified train/test split. Returns (X_train, X_test, y_train, y_test)."""
    X = df["clean_text"]
    y = df["mood"]
    return train_test_split(
        X, y,
        test_size=TEST_SIZE,
        random_state=RANDOM_SEED,
        stratify=y,
    )


if __name__ == "__main__":
    df = load_dataset()
    X_train, X_test, y_train, y_test = split(df)
    print(f"Train: {len(X_train)} | Test: {len(X_test)}")
    print("Class proportions (train):\n", y_train.value_counts(normalize=True).round(3))
