"""Train, compare, and persist the best mood-classification pipeline."""

import json
import numpy as np
import joblib
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.model_selection import cross_val_score
from sklearn.metrics import classification_report, ConfusionMatrixDisplay
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from src.config import (
    TFIDF_PARAMS, RANDOM_SEED, MODEL_PATH, METRICS_PATH, FIGURES_DIR, MOODS
)
from src.data_prep import load_dataset, split

sns.set_theme(style='whitegrid')

CANDIDATES = {
    "LogisticRegression": LogisticRegression(
        max_iter=1000, C=5.0, random_state=RANDOM_SEED
    ),
    "MultinomialNB": MultinomialNB(alpha=0.1),
    "LinearSVC": LinearSVC(
        C=1.0, max_iter=2000, random_state=RANDOM_SEED
    ),
}

CV_FOLDS = 5


def build_pipeline(clf) -> Pipeline:
    """Wrap a TF-IDF vectorizer and classifier into a single sklearn pipeline."""
    return Pipeline([
        ("tfidf", TfidfVectorizer(**TFIDF_PARAMS, stop_words="english")),
        ("clf",   clf),
    ])


def compare_models(X_train, y_train) -> str:
    """Cross-validate all candidates and return the name of the best one."""
    print(f"\n{'Model':<22} {'CV Accuracy':>12}  {'CV Macro-F1':>12}")
    print("-" * 50)
    results = {}
    for name, clf in CANDIDATES.items():
        pipe = build_pipeline(clf)
        acc  = cross_val_score(pipe, X_train, y_train,
                               cv=CV_FOLDS, scoring="accuracy").mean()
        f1   = cross_val_score(pipe, X_train, y_train,
                               cv=CV_FOLDS, scoring="f1_macro").mean()
        results[name] = {"accuracy": round(acc, 4), "f1_macro": round(f1, 4)}
        print(f"{name:<22} {acc:>12.4f}  {f1:>12.4f}")

    best_name = max(results, key=lambda k: results[k]["f1_macro"])
    print(f"\nBest model: {best_name} (macro-F1 = {results[best_name]['f1_macro']:.4f})")
    return best_name, results


def evaluate(pipe: Pipeline, X_test, y_test) -> dict:
    """Full held-out evaluation; saves confusion matrix figure."""
    y_pred = pipe.predict(X_test)

    print("\n── Classification Report ──────────────────────────────")
    print(classification_report(y_test, y_pred, target_names=MOODS))

    # Confusion matrix
    fig, ax = plt.subplots(figsize=(9, 7))
    disp = ConfusionMatrixDisplay.from_predictions(
        y_test, y_pred, display_labels=MOODS,
        ax=ax, colorbar=False, cmap="Blues",
    )
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    ax.set_title("Confusion matrix — best model")
    plt.tight_layout()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES_DIR / "confusion_matrix.png", dpi=150)
    plt.close()
    print(f"Confusion matrix saved to {FIGURES_DIR/'confusion_matrix.png'}")

    from sklearn.metrics import accuracy_score, f1_score
    return {
        "accuracy":  round(accuracy_score(y_test, y_pred), 4),
        "f1_macro":  round(f1_score(y_test, y_pred, average="macro"), 4),
        "f1_weighted": round(f1_score(y_test, y_pred, average="weighted"), 4),
    }


def main():
    df = load_dataset()
    X_train, X_test, y_train, y_test = split(df)

    best_name, cv_results = compare_models(X_train, y_train)

    # Refit best model on full training set
    best_pipe = build_pipeline(CANDIDATES[best_name])
    best_pipe.fit(X_train, y_train)

    metrics = evaluate(best_pipe, X_test, y_test)
    metrics["best_model"]  = best_name
    metrics["cv_results"]  = cv_results

    # Persist model and metrics
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_pipe, MODEL_PATH)
    print(f"\nModel saved → {MODEL_PATH}")

    METRICS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(METRICS_PATH, "w") as f:
        json.dump(metrics, f, indent=2)
    print(f"Metrics saved → {METRICS_PATH}")

    return best_pipe


if __name__ == "__main__":
    main()
