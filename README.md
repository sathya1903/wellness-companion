# Ahoum Wellness Companion — Mood Detector & Practice Recommender

> **Detect emotion from a journal entry → recommend a personalised wellness practice → log the journey over time.**

---

## Why this project / Ahoum fit

Ahoum's core proposition is a *personalised growth engine* — a diagnostic layer that understands where a user is emotionally and routes them to the right intervention. This project is a minimal implementation of exactly that loop:

1. **Diagnose** — NLP classifier reads a free-text journal entry and detects one of 8 moods.  
2. **Personalise** — a rule-aware recommender maps the detected mood to a curated wellness practice.  
3. **Track** — every interaction is logged to SQLite, enabling `GROUP BY` mood-trend queries over time.

This mirrors the *Omi integration* angle from Ahoum's stack: a lightweight, always-on layer that listens, understands, and acts — without requiring structured input from the user.

---

## Architecture

```
free-text journal entry
        │
        ▼
 clean_text()          ← lowercase, strip punctuation
        │
        ▼
 TfidfVectorizer       ← bigrams, sublinear TF, 20k features
        │
        ▼
 LogisticRegression    ← trained on 2,700 synthetic entries, 8 moods
        │
        ▼
 (mood, confidence)
        │
        ├──▶  recommender.py  → filtered & ranked wellness practice
        │
        └──▶  database.py     → journal_log table (SQLite)
                                 GROUP BY mood / day for trend queries
```

---

## Moods detected

`anxious` · `stressed` · `sad` · `angry` · `lonely` · `calm` · `grateful` · `joyful`

Related moods share vocabulary on purpose (anxious/stressed, sad/lonely, grateful/joyful) to keep the problem realistic — the model must rely on subtle n-gram differences, not trivially distinct word lists.

---

## Headline metrics (held-out test set, n = 540)

| Metric | Score |
|---|---|
| Accuracy | **0.98** |
| Macro-F1 | **0.98** |
| Weighted-F1 | **0.98** |

*Macro-F1 is the primary metric because class counts are intentionally imbalanced (anxious: 490 entries vs joyful: 216). A model that ignores minority classes can still score high accuracy — macro-F1 catches that.*

---

## Confusion matrix

![Confusion matrix](reports/figures/confusion_matrix.png)

The model occasionally confuses **stressed → anxious** and **sad → lonely** — the exact pairs that share vocabulary by design. This is the expected failure mode and would be the first target for improvement with a larger, real-world dataset.

---

## Class distribution

![Class distribution](reports/figures/class_distribution.png)

---

## Top TF-IDF terms per mood

![TF-IDF terms](reports/figures/top_tfidf_terms.png)

---

## How to run

```bash
# 1. Clone and create environment
git clone <repo-url>
cd ahoum-wellness-companion
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 2. Generate synthetic data
python data/generate_dataset.py

# 3. Train the model
python -m src.train

# 4. Launch the CLI
python app.py
```

**Then type any journal sentence:**

```
You: I feel so overwhelmed, everything is piling up and I can barely breathe.

  Detected mood : 😤  STRESSED  (confidence 52%)

  Recommended practices:
    1. Physiological Sigh  [breathwork · 2 min]
       Double inhale through the nose then long exhale — fastest known stress reset.
    2. 4-7-8 Breathing  [breathwork · 4 min]
       Inhale 4 s, hold 7 s, exhale 8 s — slows the nervous system rapidly.
```

---

## Project structure

```
ahoum-wellness-companion/
├── app.py                   # CLI entry point
├── data/
│   ├── generate_dataset.py  # Synthetic journal generator
│   └── journal_entries.csv  # 2,700 entries, 8 moods
├── notebooks/
│   └── 01_eda.ipynb         # EDA: distributions, TF-IDF terms
├── src/
│   ├── config.py            # All paths, seeds, shared params
│   ├── data_prep.py         # clean_text(), load_dataset(), split()
│   ├── train.py             # Pipeline training + model comparison
│   ├── recommender.py       # 15-practice catalog + recommend()
│   ├── database.py          # SQLite log + mood trend queries
│   └── predict.py           # End-to-end inference + logging
├── models/
│   └── best_model.joblib    # Saved sklearn pipeline
└── reports/
    ├── metrics.json
    └── figures/
        ├── class_distribution.png
        ├── length_boxplots.png
        ├── top_tfidf_terms.png
        └── confusion_matrix.png
```

---

## Limitations & next steps

- **Synthetic data** — a real deployment would need real journal entries. The vocabulary overlap is a deliberate proxy for naturalness, but real language is far messier.
- **TF-IDF ceiling** — the model hits ~98% on synthetic data because the generative process is regular. Real-world accuracy would be lower. The natural upgrade is a fine-tuned sentence-transformer (e.g., `all-MiniLM-L6-v2`) or a lightweight LLM with few-shot prompting.
- **RAG / Omi layer** — the recommender is rule-based today. An LLM + RAG layer (as in Ahoum's preferred stack) would let the system compose contextual, conversational responses rather than returning a fixed practice description.
- **Longitudinal analysis** — the SQLite `mood_trends_by_day()` query is the seed of a proper dashboard. A next step would visualise mood trajectory over weeks using the existing log table.

---

Built by Sathya Prabu · [sathyaviyash@gmail.com](mailto:sathyaviyash@gmail.com)
