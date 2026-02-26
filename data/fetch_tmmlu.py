"""
Fetch questions from TMMLU+ (Traditional Chinese, 22,690 questions)
and save them to tmmlu_questions.json for offline use.

Usage:
  pip install datasets
  python data/fetch_tmmlu.py
  python data/fetch_tmmlu.py --count 1000 --out data/tmmlu_questions.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def fetch(count: int, out_path: Path, seed: int = 42) -> None:
    try:
        from datasets import load_dataset  # type: ignore
    except ImportError:
        raise SystemExit(
            "Please install the 'datasets' package first:\n"
            "  pip install datasets"
        )

    import random

    print(f"Loading TMMLU+ from Hugging Face (this may take a moment)...")
    ds = load_dataset("ikala/tmmluplus", split="test", trust_remote_code=True)

    rng = random.Random(seed)
    indices = rng.sample(range(len(ds)), min(count, len(ds)))

    questions = []
    for i in indices:
        row = ds[i]
        choices = [row["A"], row["B"], row["C"], row["D"]]
        correct = ord(row["answer"]) - ord("A") + 1
        questions.append(
            {
                "question": row["question"],
                "choices": choices,
                "correct": correct,
                "category": row.get("subject", "general"),
                "difficulty": 5,
            }
        )

    out_path.write_text(
        json.dumps(questions, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Saved {len(questions)} questions → {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch TMMLU+ questions")
    parser.add_argument("--count", type=int, default=500)
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).parent / "tmmlu_questions.json",
    )
    args = parser.parse_args()
    fetch(args.count, args.out)


if __name__ == "__main__":
    main()
