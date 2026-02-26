# 知識王 Knowledge King

A terminal-based Chinese trivia quiz game — a clean Python rewrite of the original C++ project.

## Features

- 10 unlockable stages with escalating difficulty
- Combo multiplier system — chain correct answers for bonus points
- Time-based scoring — faster answers = higher score
- 113 built-in Traditional Chinese questions (converted from the original game)
- Optional: 22,690 Traditional Chinese questions via [TMMLU+](https://huggingface.co/datasets/ikala/tmmluplus)

## Quick Start

```bash
# Clone the repo
git clone https://github.com/YHHuan/knowledge_king.git
cd knowledge_king

# Run with built-in questions
python3 main.py

# Run with TMMLU+ questions (requires datasets package)
pip install datasets
python3 main.py --tmmlu

# Fetch TMMLU+ once and cache locally
python3 data/fetch_tmmlu.py --count 1000
```

## Scoring System

| Situation | Points |
|-----------|--------|
| Correct answer | `(combo × 10 + 90) × 2` (base), reduced by 10% per 2 seconds over 10s |
| Wrong answer | `−(combo × 10 + 90)`, combo resets to 0 |

## Stage Unlock Costs

| Stage | Cost |
|-------|------|
| 2 | 1,000 |
| 3 | 5,000 |
| 4 | 10,000 |
| 5 | 20,000 |
| 6 | 40,000 |
| 7 | 60,000 |
| 8 | 80,000 |
| 9 | 100,000 |
| 10 | 200,000 |

## Adding Questions

Questions are stored in `data/questions.json`. Each entry has:

```json
{
  "question": "問題內容",
  "choices": ["選項1", "選項2", "選項3", "選項4"],
  "correct": 1,
  "category": "history",
  "difficulty": 3
}
```

- `correct` is **1-indexed** (1 = first choice)
- `difficulty` ranges from 1 (easiest) to 10 (hardest) — used to assign questions to stages

## Open-Source Question Databases

| Dataset | Language | Questions | How to use |
|---------|----------|-----------|------------|
| [TMMLU+](https://huggingface.co/datasets/ikala/tmmluplus) | Traditional Chinese | 22,690 | `python3 main.py --tmmlu` |
| [C-Eval](https://github.com/SJTU-LIT/ceval) | Simplified Chinese | 13,948 | Download CSV, adapt format |
| [C3](https://github.com/nlpdata/c3) | Simplified Chinese | 19,577 | Download JSON, adapt format |

## Bugs Fixed from Original C++

| # | Bug | Fix |
|---|-----|-----|
| 1 | `i+2` in score loop → **infinite loop** | `i += 2` semantics |
| 2 | `no_lock[stage_num]` (wrong variable) in unlock | `no_lock[stage_number]` |
| 3 | Stage 9 unlock displayed "10000" but charged 100,000 | Fixed display |
| 4 | `main_view()` called itself recursively → stack overflow risk | Proper `while` loop |
| 5 | `goto` spaghetti code | Structured control flow |
| 6 | Stage menu only handled stages 1–5 (of 10) | All 10 stages handled |
| 7 | Correct answer never stored — always derived from `question_rand % 4` | Stored per question in JSON |

## Project Structure

```
knowledge_king/
├── main.py            — entry point & CLI args
├── game.py            — game engine
├── questions.py       — question model & loaders
├── requirements.txt
└── data/
    ├── questions.json       — 113 converted original questions
    ├── convert_questions.py — one-time converter from original question.txt
    └── fetch_tmmlu.py       — fetch & cache TMMLU+ questions
```
