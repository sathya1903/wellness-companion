"""Generate a synthetic wellness journal dataset (~2,700 entries, 8 moods)."""

import random
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import DATASET_PATH, MOODS, RANDOM_SEED

random.seed(RANDOM_SEED)

# ── Vocabulary blocks per mood ─────────────────────────────────────────────
OPENERS = {
    "anxious":  [
        "I can't stop worrying about",
        "My mind keeps racing over",
        "I feel a constant sense of dread about",
        "There's this tight feeling in my chest whenever I think about",
        "I keep second-guessing myself over",
    ],
    "stressed": [
        "Everything feels overwhelming right now because of",
        "I have so much on my plate with",
        "The pressure is building up around",
        "I'm barely keeping up with",
        "I feel stretched too thin dealing with",
    ],
    "sad": [
        "I've been feeling really down about",
        "There's a heaviness in my heart today over",
        "I keep thinking about how much I miss",
        "Everything feels grey and distant since",
        "I just feel empty when I think about",
    ],
    "lonely": [
        "I feel so isolated lately, especially around",
        "Nobody seems to understand what I'm going through with",
        "I wish I had someone to talk to about",
        "The silence is deafening when I think about",
        "I've been disconnected from everyone since",
    ],
    "angry": [
        "I'm so frustrated with",
        "It makes me furious when I think about",
        "I can't believe how unfair it is that",
        "I'm seething about",
        "The injustice of",
    ],
    "calm": [
        "I feel settled and at peace today about",
        "There's a quiet clarity as I think about",
        "I'm grounded and present, noticing",
        "Everything feels manageable when I focus on",
        "I'm breathing easy and reflecting on",
    ],
    "grateful": [
        "I'm so thankful for",
        "Today I feel deep appreciation for",
        "It means so much to me to have",
        "I'm counting my blessings, especially",
        "My heart is full when I think about",
    ],
    "joyful": [
        "I'm absolutely delighted by",
        "Today has been wonderful because of",
        "I feel so alive and excited about",
        "There's so much happiness in my life right now, especially with",
        "I'm beaming with joy over",
    ],
}

TOPICS = {
    "anxious":  ["my upcoming presentation", "the job interview next week",
                 "my health test results", "the meeting with my manager",
                 "the flight I have to take", "money and bills"],
    "stressed": ["my deadlines at work", "all the chores piling up",
                 "the project that's behind schedule", "family obligations",
                 "studying for exams", "the renovation at home"],
    "sad":      ["losing my pet", "a friendship that drifted apart",
                 "the end of that relationship", "missing my family",
                 "the job I didn't get", "a memory from the past"],
    "lonely":   ["living alone in a new city", "not being invited",
                 "working from home with no one to talk to",
                 "the silence in my apartment", "missing old friends",
                 "feeling like an outsider"],
    "angry":    ["being treated unfairly at work", "someone breaking my trust",
                 "the system that keeps failing people",
                 "a rude comment that was made", "feeling ignored",
                 "an injustice I witnessed"],
    "calm":     ["my morning routine", "the walk I took in the park",
                 "the book I'm reading", "my breathing practice",
                 "the quiet evening at home", "the steady progress I'm making"],
    "grateful": ["my supportive family", "a friend who checked in on me",
                 "having a warm home", "my health today",
                 "a small kindness from a stranger", "the opportunity I was given"],
    "joyful":   ["finishing the project I worked hard on",
                 "the celebration with friends",
                 "finally achieving my fitness goal",
                 "a surprise that made my day",
                 "hearing good news I'd been waiting for",
                 "a perfect day outdoors"],
}

# Shared vocabulary — anxious/stressed overlap, sad/lonely overlap, grateful/joyful overlap
BODY_SENTENCES = {
    "anxious":  [
        "My thoughts spiral and I struggle to focus on anything else.",
        "I keep imagining worst-case scenarios even when I try to stop.",
        "The uncertainty is the hardest part — I wish I knew the outcome.",
        "I've been losing sleep over this and it's affecting my whole day.",
        "Even small things feel loaded with worry right now.",
        # shared with stressed:
        "The pressure feels relentless and I don't know how to slow down.",
        "I keep checking my phone hoping something will resolve itself.",
    ],
    "stressed": [
        "My to-do list never seems to shrink no matter how hard I work.",
        "I skipped lunch again just to get things done and I still feel behind.",
        "I can't seem to find a moment to breathe or reset.",
        "My shoulders are tense and I keep clenching my jaw.",
        "I feel pulled in too many directions at once.",
        # shared with anxious:
        "My mind keeps racing and I can't quiet it down.",
        "The worry about what might go wrong is constant.",
    ],
    "sad":      [
        "Everything reminds me of what I've lost and it aches.",
        "I find it hard to feel motivated even for things I usually enjoy.",
        "The weight of it sits on my chest all day.",
        "I cried today without really understanding why.",
        "It's like a fog that won't lift no matter what I do.",
        # shared with lonely:
        "I feel disconnected, like I'm watching life happen from behind glass.",
        "I wish someone would notice how I'm really feeling.",
    ],
    "lonely":   [
        "I scroll through my phone but nobody I want to hear from messages me.",
        "Even in a crowd I feel like I don't quite belong.",
        "I talk to myself more than I talk to other people.",
        "I miss having a person who really knows me.",
        "The quiet in my apartment feels louder than usual today.",
        # shared with sad:
        "There's a sadness underneath everything that I can't shake.",
        "I feel unseen, like I could disappear and few would notice.",
    ],
    "angry":    [
        "I keep replaying what happened and each time I get more furious.",
        "It's hard to let go when the other person doesn't even acknowledge it.",
        "My jaw is tight and I need to move my body to get this out.",
        "I vented to a friend but I'm still not over it.",
        "I know holding onto this anger only hurts me but I can't help it.",
        "The unfairness of the situation is all I can think about.",
    ],
    "calm":     [
        "I feel centred and able to take things one step at a time.",
        "My breathing is slow and even and the day feels workable.",
        "I'm not rushing. Things will unfold as they need to.",
        "There's a gentle stillness I've been able to hold onto today.",
        "I feel like myself — steady and clear.",
        "Even small moments feel rich and worth noticing.",
    ],
    "grateful": [
        "I realise how much I have when I pause and actually look.",
        "Gratitude fills up the spaces that worry usually occupies.",
        "Even difficult moments have taught me something valuable.",
        "I want to hold on to this feeling and not rush past it.",
        "Saying thank you — even silently — changes how the whole day feels.",
        # shared with joyful:
        "My heart feels light and I keep smiling for no reason in particular.",
        "I feel connected to the people around me in a warm way.",
    ],
    "joyful":   [
        "I keep replaying the moment in my head because it makes me smile every time.",
        "There's an energy in me that makes me want to dance or sing.",
        "I shared the news with someone I love and their reaction made it even better.",
        "Life feels full of possibility today and I want to soak it in.",
        "I feel like the best version of myself right now.",
        # shared with grateful:
        "I'm so thankful this is my life and I don't want to take it for granted.",
        "I feel a deep warmth and contentment that's hard to put into words.",
    ],
}

FILLERS = [
    "I'm trying to take it one day at a time.",
    "Writing this down already helps a little.",
    "I don't have all the answers but I know this feeling will pass.",
    "I'll try to be kinder to myself today.",
    "Tomorrow is another chance to try again.",
    "I just needed to get this out of my head.",
    "I'm going to try to rest tonight and see how things look in the morning.",
    "Naming the feeling is the first step, I think.",
]

# Realistic class weights (imbalanced — reflects real journals)
MOOD_WEIGHTS = {
    "anxious":  0.18,
    "stressed": 0.17,
    "sad":      0.14,
    "lonely":   0.10,
    "angry":    0.09,
    "calm":     0.13,
    "grateful": 0.11,
    "joyful":   0.08,
}

TOTAL = 2700
NOISE_RATE = 0.03  # 3% label noise


def build_entry(mood: str) -> str:
    """Compose a short multi-sentence journal entry for a given mood."""
    opener = random.choice(OPENERS[mood])
    topic  = random.choice(TOPICS[mood])
    body1  = random.choice(BODY_SENTENCES[mood])
    body2  = random.choice(BODY_SENTENCES[mood])
    filler = random.choice(FILLERS)
    return f"{opener} {topic}. {body1} {body2} {filler}"


def noisy_label(mood: str) -> str:
    """Return a different mood with probability NOISE_RATE, else the true label."""
    if random.random() < NOISE_RATE:
        others = [m for m in MOODS if m != mood]
        return random.choice(others)
    return mood


def main():
    rows = []
    for mood, weight in MOOD_WEIGHTS.items():
        n = round(TOTAL * weight)
        for _ in range(n):
            text  = build_entry(mood)
            label = noisy_label(mood)
            rows.append({"text": text, "mood": label})

    random.shuffle(rows)

    DATASET_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(DATASET_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["text", "mood"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} entries to {DATASET_PATH}")

    # Quick sanity check
    from collections import Counter
    counts = Counter(r["mood"] for r in rows)
    for m in MOODS:
        print(f"  {m:10s}: {counts[m]}")


if __name__ == "__main__":
    main()
