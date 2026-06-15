#!/usr/bin/env python3
"""Dutch teacher session runner."""

import json
import sys
import datetime
from pathlib import Path

BASE = Path(__file__).parent
CURRICULUM = BASE / "curriculum.json"
PROGRESS = BASE / "progress.json"

RESET = "\033[0m"
BOLD = "\033[1m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
MAGENTA = "\033[95m"
RED = "\033[91m"
BLUE = "\033[94m"
DIM = "\033[2m"


def c(color, text):
    return f"{color}{text}{RESET}"


def hr(char="─", width=60):
    return char * width


def load_json(path):
    with open(path) as f:
        return json.load(f)


def save_progress(progress):
    with open(PROGRESS, "w") as f:
        json.dump(progress, f, indent=2)


def get_lesson(curriculum, lesson_id):
    for lesson in curriculum["lessons"]:
        if lesson["id"] == lesson_id:
            return lesson
    return None


def print_banner():
    print()
    print(c(CYAN, "╔══════════════════════════════════════════════════════════╗"))
    print(c(CYAN, "║") + c(BOLD + YELLOW, "       🇳🇱  DUTCH LEARNING SESSION — Goedenavond!          ") + c(CYAN, "║"))
    print(c(CYAN, "╚══════════════════════════════════════════════════════════╝"))
    now = datetime.datetime.now()
    print(c(DIM, f"  {now.strftime('%A, %d %B %Y — %H:%M')} (Amsterdam time)"))
    print()


def print_recap(lesson):
    print(c(BOLD + MAGENTA, f"📖 RECAP — Les {lesson['id']}: {lesson['title']}"))
    print(c(DIM, hr()))
    print(c(YELLOW, "Key vocabulary from last time:"))
    items = list(lesson["vocabulary"].items())[:8]
    for dutch, english in items:
        print(f"  {c(BOLD, dutch):<30} {c(DIM, english)}")
    print()
    print(c(YELLOW, "Grammar reminder:"))
    print(f"  {c(BOLD, lesson['grammar']['point'])}")
    print()
    print(c(YELLOW, "Quick check — answer in Dutch:"))
    if lesson["exercises"]:
        print(f"  {lesson['exercises'][0]}")
        print(c(DIM, f"  Answer: {lesson['exercise_answers'][0]}"))
    print()


def print_lesson(lesson, is_review=False):
    label = "REVIEW" if is_review else "NEW"
    print(c(BOLD + GREEN, f"✏️  {label} LESSON — Les {lesson['id']}: {lesson['title']}"))
    print(c(DIM, f"  Week {lesson['week']}  •  ~25 minutes"))
    print(c(DIM, hr()))

    print(c(YELLOW, "\n📚 Topics today:"))
    for topic in lesson["topics"]:
        print(f"  • {topic}")

    print(c(YELLOW, "\n🗣️ Vocabulary:"))
    for dutch, english in lesson["vocabulary"].items():
        print(f"  {c(BOLD, dutch):<35} {english}")

    print(c(YELLOW, "\n📐 Grammar:"))
    print(c(BOLD, f"  {lesson['grammar']['point']}"))
    print(f"  {lesson['grammar']['explanation']}")
    print()
    print(c(DIM, "  Examples:"))
    for ex in lesson["grammar"]["examples"]:
        print(f"    • {ex}")

    print(c(YELLOW, "\n💬 Dialogue: " + lesson["dialogue"]["title"]))
    for line in lesson["dialogue"]["lines"]:
        speaker = c(BOLD + CYAN, f"  {line['speaker']:>2}:") if line["speaker"] not in ("Ober", "Gast", "Klant", "Verkoper") else c(BOLD + MAGENTA, f"  {line['speaker']:>8}:")
        print(f"{speaker} {line['dutch']}")
        print(c(DIM, f"        {line['english']}"))

    print(c(YELLOW, "\n✍️  Exercises (try before reading the answers!):"))
    for i, ex in enumerate(lesson["exercises"], 1):
        print(f"  {i}. {ex}")
    print()
    print(c(DIM, "  Answers:"))
    for i, ans in enumerate(lesson["exercise_answers"], 1):
        print(c(DIM, f"  {i}. {ans}"))
    print()


def advance_lesson(progress, curriculum):
    total = len(curriculum["lessons"])
    progress["last_completed_lesson"] = progress["current_lesson"]
    progress["sessions_completed"] = progress.get("sessions_completed", 0) + 1
    progress["last_session_date"] = datetime.date.today().isoformat()
    if progress["current_lesson"] < total:
        progress["current_lesson"] += 1
    save_progress(progress)


def check_time_window():
    now = datetime.datetime.now()
    hour = now.hour
    # Evening 18-20 or Night 21-23
    return 18 <= hour < 20 or 21 <= hour < 23


def print_next_session_hint(progress, curriculum):
    total = len(curriculum["lessons"])
    current = progress["current_lesson"]
    if current <= total:
        next_lesson = get_lesson(curriculum, current)
        if next_lesson:
            print(c(DIM, f"  Next session → Les {next_lesson['id']}: {next_lesson['title']}  (Week {next_lesson['week']})"))
    weeks_done = (progress["sessions_completed"]) // 2
    print(c(DIM, f"  Progress: {progress['sessions_completed']} sessions done • ~Week {max(1, weeks_done + 1)} of 12"))
    print()


def main():
    show_lesson_arg = "--lesson" in sys.argv
    advance_arg = "--advance" in sys.argv
    force_arg = "--force" in sys.argv

    curriculum = load_json(CURRICULUM)
    progress = load_json(PROGRESS)
    total = len(curriculum["lessons"])

    in_window = check_time_window()

    print_banner()

    if not in_window and not force_arg and not show_lesson_arg:
        print(c(YELLOW, "  Het is nu geen studietijd. (It's not study time yet.)"))
        print(c(DIM, "  Your scheduled sessions: Evenings 18-20 and Nights 21-23 (CET)"))
        print(c(DIM, "  Run with --force to show a lesson anyway."))
        print()
        print_next_session_hint(progress, curriculum)
        return

    current_id = progress["current_lesson"]
    last_id = progress["last_completed_lesson"]

    if current_id > total:
        print(c(BOLD + GREEN, "🎉 Gefeliciteerd! You have completed the full A1/A2 course!"))
        print("   Ik ben trots op je! Keep practicing — consider enrolling in a B1 course.")
        print()
        return

    if last_id > 0:
        last_lesson = get_lesson(curriculum, last_id)
        if last_lesson:
            print_recap(last_lesson)
            print(c(DIM, hr("─")))
            print()

    current_lesson = get_lesson(curriculum, current_id)
    if current_lesson:
        print_lesson(current_lesson)

    if advance_arg:
        advance_lesson(progress, curriculum)
        print(c(GREEN, f"  ✓ Les {current_id} marked complete. Volgende les is Les {progress['current_lesson']}!"))
        print()
    else:
        print(c(DIM, "  When you're done: run `python dutch_learning/teacher.py --advance` to mark complete."))
        print()

    print_next_session_hint(progress, curriculum)


if __name__ == "__main__":
    main()
