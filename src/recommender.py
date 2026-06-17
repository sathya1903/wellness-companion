"""Wellness practice catalog and mood-to-practice recommender.

Mirrors Ahoum's 'diagnostic engine → personalized journey' model:
  detected mood + confidence → filtered practices → ranked by support/savouring type.
"""

from typing import List, Tuple

NEGATIVE_MOODS = {"anxious", "stressed", "sad", "angry", "lonely"}
POSITIVE_MOODS = {"calm", "grateful", "joyful"}

CATALOG = [
    {
        "id": "b01", "name": "Box Breathing", "category": "breathwork",
        "target_moods": ["anxious", "stressed", "angry"],
        "duration": "5 min",
        "description": "Inhale 4 s · hold 4 s · exhale 4 s · hold 4 s — activates the parasympathetic system.",
    },
    {
        "id": "b02", "name": "4-7-8 Breathing", "category": "breathwork",
        "target_moods": ["anxious", "stressed"],
        "duration": "4 min",
        "description": "Inhale 4 s, hold 7 s, exhale 8 s — slows the nervous system rapidly.",
    },
    {
        "id": "m01", "name": "Body Scan Meditation", "category": "meditation",
        "target_moods": ["anxious", "sad", "lonely", "stressed"],
        "duration": "10 min",
        "description": "Systematically relax each body area to break the tension-emotion loop.",
    },
    {
        "id": "m02", "name": "Loving-Kindness (Metta)", "category": "meditation",
        "target_moods": ["lonely", "angry", "sad"],
        "duration": "10 min",
        "description": "Send compassion to yourself and others to dissolve isolation and resentment.",
    },
    {
        "id": "m03", "name": "Open Awareness Sit", "category": "meditation",
        "target_moods": ["calm", "grateful"],
        "duration": "15 min",
        "description": "Rest in open awareness — deepens equanimity when you're already settled.",
    },
    {
        "id": "j01", "name": "Three Gratitudes", "category": "journaling",
        "target_moods": ["sad", "lonely", "stressed", "angry"],
        "duration": "5 min",
        "description": "Write three specific things you're grateful for to shift cognitive focus.",
    },
    {
        "id": "j02", "name": "Emotion Labelling Journal", "category": "journaling",
        "target_moods": ["anxious", "angry", "sad", "stressed"],
        "duration": "7 min",
        "description": "Name the emotion, locate it in the body, and describe what triggered it.",
    },
    {
        "id": "j03", "name": "Savouring Journal", "category": "journaling",
        "target_moods": ["joyful", "grateful", "calm"],
        "duration": "5 min",
        "description": "Describe a positive moment in sensory detail to extend its positive impact.",
    },
    {
        "id": "mv01", "name": "Brisk Walk (Outdoor)", "category": "movement",
        "target_moods": ["angry", "stressed", "anxious", "sad"],
        "duration": "15 min",
        "description": "Rhythmic outdoor movement lowers cortisol and shifts emotional state quickly.",
    },
    {
        "id": "mv02", "name": "Gentle Yoga Flow", "category": "movement",
        "target_moods": ["anxious", "stressed", "sad", "lonely"],
        "duration": "20 min",
        "description": "Slow, breath-linked movement releases held tension and encourages self-compassion.",
    },
    {
        "id": "g01", "name": "Gratitude Letter", "category": "gratitude",
        "target_moods": ["grateful", "joyful"],
        "duration": "10 min",
        "description": "Write a letter of appreciation to someone — deepens relational warmth.",
    },
    {
        "id": "c01", "name": "Reach-Out Challenge", "category": "connection",
        "target_moods": ["lonely", "sad"],
        "duration": "5 min",
        "description": "Send one genuine message to someone you've been meaning to contact.",
    },
    {
        "id": "c02", "name": "Mindful Tea / Coffee Ritual", "category": "connection",
        "target_moods": ["calm", "joyful", "grateful"],
        "duration": "10 min",
        "description": "Fully attend to the preparation and taste — anchors joy in the present.",
    },
    {
        "id": "b03", "name": "Physiological Sigh", "category": "breathwork",
        "target_moods": ["angry", "stressed", "anxious"],
        "duration": "2 min",
        "description": "Double inhale through the nose then long exhale — fastest known stress reset.",
    },
    {
        "id": "m04", "name": "Visualization — Safe Place", "category": "meditation",
        "target_moods": ["anxious", "lonely", "sad"],
        "duration": "8 min",
        "description": "Mentally inhabit a place of complete safety and comfort to soothe the nervous system.",
    },
]

WHY_TEMPLATES = {
    "breathwork":   "Your nervous system responds directly to breath — this technique interrupts the {mood} response within minutes.",
    "meditation":   "Sitting with {mood} rather than fighting it — even briefly — loosens its grip and builds emotional flexibility.",
    "journaling":   "Externalising {mood} on paper reduces its intensity and helps you find the story behind the feeling.",
    "movement":     "Physical movement metabolises stress hormones and shifts the body state that is sustaining your {mood}.",
    "gratitude":    "Directing attention to what's working alongside your {mood} expands your emotional range without denying the feeling.",
    "connection":   "Reaching outward is the antidote to {mood} — even a small moment of contact recalibrates your social nervous system.",
}


def recommend(mood: str, confidence: float, n: int = 2) -> List[dict]:
    """Return n recommended practices for the detected mood.

    Negative moods get support-type practices; positive moods get savouring
    practices. Within each group, ranks by practice duration (shorter first).
    """
    matches = [p for p in CATALOG if mood in p["target_moods"]]

    if not matches:
        matches = CATALOG[:n]

    # Prefer shorter practices for high-confidence negative states (quick relief first)
    def sort_key(p):
        mins = int(p["duration"].split()[0])
        return mins

    matches.sort(key=sort_key)
    top = matches[:n]

    results = []
    for p in top:
        why_template = WHY_TEMPLATES.get(p["category"], "A helpful practice for {mood}.")
        results.append({
            **p,
            "why": why_template.format(mood=mood),
            "confidence": round(confidence, 3),
        })
    return results


if __name__ == "__main__":
    for mood in ["anxious", "sad", "stressed", "angry", "lonely", "calm", "grateful", "joyful"]:
        recs = recommend(mood, confidence=0.85)
        print(f"\n[{mood.upper()}]")
        for r in recs:
            print(f"  → {r['name']} ({r['category']}, {r['duration']})")
            print(f"     {r['why']}")
