"""
One-time converter: original question.txt (Big5/CP950) → questions.json

The original C++ code read the file with:
  fscanf(f, "%s", &lv1[i].question)   × 5 tokens per question

But %s stops at whitespace, so multi-word questions were broken in C++.
We re-parse properly here by treating 5 consecutive non-blank lines as
one question block: [question_text, choice1, choice2, choice3, choice4].

The original answer key was derived from question_rand % 4:
  q_rand % 4 == 1 → answer 1
  q_rand % 4 == 2 → answer 2
  q_rand % 4 == 3 → answer 3
  q_rand % 4 == 0 → answer 4

For a 0-indexed question at position i, q_rand = i + 1:
  correct = (i % 4) + 1   (cycles 1, 2, 3, 4, 1, 2, …)

This was a design flaw — the correct answer was never stored in the file,
it was always derived from the question's position. We preserve the mapping
here so the converted JSON stays consistent with the original game, but
annotate each entry so it can be corrected by hand later.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

# Prefixes to strip from choice lines: (1), 1., A., A:, (A), 1: etc.
_CHOICE_PREFIX = re.compile(
    r"^\s*[\(\[]?[1-4A-Da-d][\)\]\.:\s]\s*"
)


def strip_prefix(text: str) -> str:
    return _CHOICE_PREFIX.sub("", text).strip()


def parse_questions(lines: list[str]) -> list[dict]:
    """Group non-blank lines into 5-line blocks and parse each."""
    non_blank = [ln.strip() for ln in lines if ln.strip()]
    # Remove trailing placeholder lines (e.g. "114.", "115.", …)
    non_blank = [ln for ln in non_blank if not re.match(r"^\d+\.\s*$", ln)]

    questions = []
    i = 0
    q_index = 0
    while i + 4 < len(non_blank):
        question = non_blank[i].strip()
        choices = [strip_prefix(non_blank[i + j]) for j in range(1, 5)]

        # Correct answer based on original mod-4 scheme (1-indexed)
        correct = (q_index % 4) + 1

        questions.append(
            {
                "question": question,
                "choices": choices,
                "correct": correct,
                "category": "general",
                "difficulty": 1,
                "note": "correct_answer_derived_from_position_mod4_verify_manually",
            }
        )
        i += 5
        q_index += 1

    return questions


def main() -> None:
    src = Path(__file__).parent.parent.parent / "DEV C++ for knowledge king" / "question.txt"
    dst = Path(__file__).parent / "questions.json"

    if not src.exists():
        # Try relative path from data/ directory
        src = Path(__file__).parent / "question.txt"

    if not src.exists():
        print(f"Source not found: {src}")
        return

    # Try CP950 (Big5 superset used by Windows Traditional Chinese)
    for encoding in ("cp950", "big5", "utf-8"):
        try:
            lines = src.read_text(encoding=encoding).splitlines()
            break
        except (UnicodeDecodeError, LookupError):
            continue
    else:
        print("Could not decode question.txt with any known encoding.")
        return

    questions = parse_questions(lines)
    dst.write_text(json.dumps(questions, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Converted {len(questions)} questions → {dst}")


if __name__ == "__main__":
    main()
