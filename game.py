"""
Knowledge King — game engine.

Original C++ bugs fixed in this Python rewrite:
  1. Infinite loop: `i+2` → `i += 2` in score penalty calculation
  2. Wrong variable: `no_lock[stage_num]` → `no_lock[stage_number]` in unlock
  3. Stage display bug for stage 9 (showed "10000" but set 100000)
  4. Recursive main_view() calls (stack overflow risk) → proper loop
  5. goto spaghetti → structured control flow
  6. Stage menu only handled stages 1-5 despite 10 stages
  7. Correct answer derived from question_rand%4, not stored in data
"""
from __future__ import annotations

import os
import random
import time
from pathlib import Path

from questions import Question, load_questions

STAGE_COUNT = 10
QUESTIONS_PER_GAME = 5
STAGE_UNLOCK_COSTS: dict[int, int] = {
    2: 1_000,
    3: 5_000,
    4: 10_000,
    5: 20_000,
    6: 40_000,
    7: 60_000,
    8: 80_000,
    9: 100_000,
    10: 200_000,
}
# Roughly divide questions into 10 difficulty bands
STAGE_DIFFICULTY_RANGE: dict[int, tuple[int, int]] = {
    1: (1, 3),
    2: (1, 4),
    3: (2, 5),
    4: (3, 6),
    5: (4, 7),
    6: (5, 8),
    7: (6, 8),
    8: (7, 9),
    9: (8, 10),
    10: (9, 10),
}


def _clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def _pause() -> None:
    input("\n按 Enter 繼續...")


def _divider(char: str = "─", width: int = 50) -> None:
    print(char * width)


class KnowledgeKing:
    def __init__(self, use_tmmlu: bool = False, tmmlu_count: int = 500) -> None:
        self.money: int = 0
        self.combo: int = 0
        # Stage 1 is always unlocked; stages 2-10 start locked
        self.unlocked: list[bool] = [True] + [False] * (STAGE_COUNT - 1)

        data_dir = Path(__file__).parent / "data"
        self.questions: list[Question] = load_questions(
            data_dir=data_dir,
            use_tmmlu=use_tmmlu,
            tmmlu_count=tmmlu_count,
        )

    # ──────────────────────────── public entry ─────────────────────────── #

    def run(self) -> None:
        _clear()
        print("=" * 50)
        print("           知識王  Knowledge King")
        print("=" * 50)
        _pause()
        while True:
            self._main_menu()

    # ─────────────────────────── main menu ─────────────────────────────── #

    def _main_menu(self) -> None:
        while True:
            _clear()
            self._print_stages()
            _divider()
            raw = input("請輸入關卡編號 (0 = 離開): ").strip()
            if raw == "0":
                print("感謝遊玩，再見！")
                raise SystemExit

            if not raw.isdigit():
                print("請輸入數字")
                time.sleep(0.8)
                continue

            stage = int(raw)
            if not (1 <= stage <= STAGE_COUNT):
                print(f"請輸入 1–{STAGE_COUNT}")
                time.sleep(0.8)
                continue

            if not self.unlocked[stage - 1]:
                self._try_unlock_stage(stage)
            else:
                self._stage_menu(stage)

    # ─────────────────────────── stage menu ────────────────────────────── #

    def _stage_menu(self, stage: int) -> None:
        _clear()
        _divider()
        print(f"  第 {stage} 關卡")
        _divider()
        print("1. 單人挑戰")
        print("0. 返回")
        _divider()

        while True:
            raw = input("請選擇: ").strip()
            if raw == "0":
                return
            if raw == "1":
                self._single_player_game(stage)
                return
            print("請輸入有效選項")

    # ─────────────────────────── single player ─────────────────────────── #

    def _single_player_game(self, stage: int) -> None:
        _clear()
        print("=" * 50)
        print("         單人挑戰模式")
        print("=" * 50)
        print(f"共 {QUESTIONS_PER_GAME} 題")
        print("每答對一題 基礎分 × combo 加成")
        print("連續答對可提升 combo 倍率！")
        print("答錯會扣分並重置 combo")
        print("時間越快，得分越高！")
        _pause()

        stage_qs = self._get_stage_questions(stage)
        if not stage_qs:
            print("此關卡暫無題目，請先加載更多題目。")
            _pause()
            return

        self.combo = 0
        sample = stage_qs[: QUESTIONS_PER_GAME]

        for idx, question in enumerate(sample, start=1):
            _clear()
            _divider()
            print(f"  第 {idx} / {len(sample)} 題   |   金幣: {self.money}   |   Combo: x{self.combo}")
            _divider()
            self._display_question(question)

            start_ts = time.time()
            answer = self._ask_answer()
            elapsed = time.time() - start_ts

            correct = answer == question.correct
            self._process_answer(correct, elapsed, question.correct)
            _pause()

        _clear()
        _divider()
        print("  本局結束！")
        _divider()
        print(f"  目前金幣：{self.money}")
        _pause()

    # ─────────────────────────── unlock stage ──────────────────────────── #

    def _try_unlock_stage(self, stage: int) -> None:
        cost = STAGE_UNLOCK_COSTS.get(stage)
        if cost is None:
            return

        _clear()
        _divider()
        print(f"  第 {stage} 關卡尚未解鎖")
        _divider()
        print(f"  解鎖費用：{cost:,} 金幣")
        print(f"  目前金幣：{self.money:,}")
        _divider()

        choice = input("是否解鎖？(Y/N): ").strip().upper()
        if choice == "Y":
            if self.money >= cost:
                self.money -= cost
                self.unlocked[stage - 1] = True  # Bug fix: was stage_num (global) in C++
                print("  ✓ 解鎖成功！")
            else:
                print("  ✗ 金幣不足！")
        _pause()

    # ─────────────────────────── helpers ───────────────────────────────── #

    def _get_stage_questions(self, stage: int) -> list[Question]:
        lo, hi = STAGE_DIFFICULTY_RANGE[stage]
        pool = [q for q in self.questions if lo <= q.difficulty <= hi]
        if not pool:
            # Fallback: split questions evenly across stages
            per = max(1, len(self.questions) // STAGE_COUNT)
            start = (stage - 1) * per
            pool = self.questions[start: start + per]
        random.shuffle(pool)
        return pool

    def _display_question(self, q: Question) -> None:
        print(f"\n{q.question}\n")
        labels = ["１", "２", "３", "４"]
        for label, choice in zip(labels, q.choices):
            print(f"  {label}.  {choice}")
        print()

    def _ask_answer(self) -> int:
        while True:
            raw = input("你的答案 (1-4): ").strip()
            if raw in ("1", "2", "3", "4"):
                return int(raw)
            print("請輸入 1、2、3 或 4")

    def _process_answer(self, correct: bool, elapsed: float, real_ans: int) -> None:
        _divider()
        if correct:
            score = self._calc_score(elapsed)
            self.combo += 1
            self.money += score
            print(f"  ✓ 答對了！  Combo x{self.combo}")
            print(f"  用時：{elapsed:.1f} 秒")
            print(f"  本題得分：+{score}")
        else:
            penalty = (self.combo * 10 + 90)
            self.money -= penalty
            self.combo = 0
            print(f"  ✗ 答錯了！  正確答案是 {real_ans}")
            print(f"  本題扣分：-{penalty}")
        _divider()
        print(f"  目前金幣：{self.money:,}")

    def _calc_score(self, elapsed: float) -> int:
        """
        Score formula (fixed from C++ original):
          base = (combo × 10 + 90) × 2
          For every 2 seconds over 10s, multiply by 0.9 (or subtract 10 if ≤ 0)

        C++ bug: `for(int i=1; i<time_a; i+2)` — i never changed → infinite loop.
        Fixed: use `i += 2` semantics (step-by-2 loop).
        """
        base = (self.combo * 10 + 90) * 2
        overtime_seconds = max(0.0, elapsed - 10.0)
        steps = int(overtime_seconds) // 2  # equivalent to i += 2 steps
        score = base
        for _ in range(steps):
            if score > 0:
                score = score * 9 // 10
            else:
                score -= 10
        return score

    def _print_stages(self) -> None:
        print(f"\n  知識王   |   金幣: {self.money:,}\n")
        _divider()
        for i in range(STAGE_COUNT):
            if self.unlocked[i]:
                status = "解鎖"
            else:
                cost = STAGE_UNLOCK_COSTS.get(i + 1, 0)
                status = f"🔒 {cost:,} 金幣"
            print(f"  第 {i + 1:2d} 關   {status}")
        _divider()
