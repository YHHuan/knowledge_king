"""
Question model and loader for Knowledge King.
Supports loading from local JSON or fetching from TMMLU+ (Hugging Face).
"""
from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Question:
    question: str
    choices: list[str]   # exactly 4 choices
    correct: int         # 1-indexed correct answer
    category: str = "general"
    difficulty: int = 1  # 1-10


def load_local(path: Path) -> list[Question]:
    """Load questions from a local JSON file."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return [
        Question(
            question=item["question"],
            choices=item["choices"],
            correct=item["correct"],
            category=item.get("category", "general"),
            difficulty=item.get("difficulty", 1),
        )
        for item in data
    ]


def load_tmmlu(num_questions: int = 500, seed: int = 42) -> list[Question]:
    """
    Fetch Traditional Chinese multiple-choice questions from TMMLU+.
    Requires: pip install datasets

    TMMLU+ has 22,690 questions across 66 subjects in Traditional Chinese.
    https://huggingface.co/datasets/ikala/tmmluplus
    """
    try:
        from datasets import load_dataset  # type: ignore
    except ImportError:
        raise ImportError(
            "Install the 'datasets' package to use TMMLU+:\n"
            "  pip install datasets"
        )

    ds = load_dataset("ikala/tmmluplus", split="test", trust_remote_code=True)
    rng = random.Random(seed)
    indices = rng.sample(range(len(ds)), min(num_questions, len(ds)))

    questions = []
    for i in indices:
        row = ds[i]
        # TMMLU+ format: question, A, B, C, D, answer (one of A/B/C/D)
        choices = [row["A"], row["B"], row["C"], row["D"]]
        correct = ord(row["answer"]) - ord("A") + 1  # convert A→1, B→2, etc.
        questions.append(
            Question(
                question=row["question"],
                choices=choices,
                correct=correct,
                category=row.get("subject", "general"),
                difficulty=_tmmlu_difficulty(row.get("subject", "")),
            )
        )
    return questions


def _tmmlu_difficulty(subject: str) -> int:
    """Rough difficulty mapping by subject level."""
    elementary = {"國小", "elementary"}
    hard = {"醫學", "法律", "會計", "professional"}
    if any(k in subject.lower() for k in elementary):
        return 2
    if any(k in subject.lower() for k in hard):
        return 8
    return 5


def load_questions(
    data_dir: Path | None = None,
    use_tmmlu: bool = False,
    tmmlu_count: int = 500,
) -> list[Question]:
    """
    Load questions with the following priority:
      1. Local data/questions.json (original converted questions)
      2. TMMLU+ (if use_tmmlu=True and 'datasets' is installed)
    """
    questions: list[Question] = []

    if data_dir is None:
        data_dir = Path(__file__).parent / "data"

    local_path = data_dir / "questions.json"
    if local_path.exists():
        questions.extend(load_local(local_path))

    if use_tmmlu:
        try:
            tmmlu_qs = load_tmmlu(tmmlu_count)
            questions.extend(tmmlu_qs)
            print(f"[info] Loaded {len(tmmlu_qs)} questions from TMMLU+")
        except ImportError as e:
            print(f"[warning] {e}")
        except Exception as e:
            print(f"[warning] Could not load TMMLU+: {e}")

    return questions
