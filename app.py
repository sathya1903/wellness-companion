"""CLI entry point — type a journal line and get mood + practice recommendation."""

import sys
from src.predict import analyse


BANNER = """
╔══════════════════════════════════════════════════════╗
║       Ahoum Wellness Companion  — Mood Detector     ║
║  Type your journal entry and press Enter.           ║
║  Type 'quit' or press Ctrl-C to exit.               ║
╚══════════════════════════════════════════════════════╝
"""

MOOD_EMOJI = {
    "anxious":  "😰", "stressed":  "😤", "sad":      "😢",
    "angry":    "😠", "lonely":    "😔", "calm":     "😌",
    "grateful": "🙏", "joyful":    "😊",
}


def run():
    print(BANNER)
    try:
        while True:
            try:
                entry = input("You: ").strip()
            except EOFError:
                break

            if not entry:
                continue
            if entry.lower() in {"quit", "exit", "q"}:
                print("Take care. 🌿")
                break

            result = analyse(entry)
            mood  = result["mood"]
            conf  = result["confidence"]
            emoji = MOOD_EMOJI.get(mood, "")

            print(f"\n  Detected mood : {emoji}  {mood.upper()}  (confidence {conf:.0%})")
            print(f"\n  Recommended practices:")
            for i, rec in enumerate(result["recommendations"], 1):
                print(f"    {i}. {rec['name']}  [{rec['category']} · {rec['duration']}]")
                print(f"       {rec['description']}")
                print(f"       Why: {rec['why']}")
            print()

    except KeyboardInterrupt:
        print("\nTake care. 🌿")


if __name__ == "__main__":
    run()
