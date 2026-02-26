"""
Knowledge King — entry point.

Usage:
  python main.py               # local questions only
  python main.py --tmmlu       # also fetch from TMMLU+ (Traditional Chinese, 22k+ questions)
  python main.py --tmmlu --count 200
"""
import argparse
import sys

from game import KnowledgeKing


def main() -> None:
    parser = argparse.ArgumentParser(description="知識王 Knowledge King")
    parser.add_argument(
        "--tmmlu",
        action="store_true",
        help="Load additional questions from TMMLU+ (requires: pip install datasets)",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=500,
        metavar="N",
        help="Number of TMMLU+ questions to fetch (default: 500)",
    )
    args = parser.parse_args()

    try:
        game = KnowledgeKing(use_tmmlu=args.tmmlu, tmmlu_count=args.count)
        game.run()
    except KeyboardInterrupt:
        print("\n\n遊戲結束，掰掰！")
        sys.exit(0)


if __name__ == "__main__":
    main()
