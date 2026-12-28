"""What each limit would have done with a saved run.

    uv run python -m desk.limit runs/qwen3-4b-instruct-2507-q4_K_M.json
"""

import json
import sys
from pathlib import Path

from desk.run import ROOT, load
from desk.score import outcome


def at_limit(rows, cases, limit):
    """Returns (plans shown, wrong plans among them, plans held back)."""
    plans = [row for row in rows if row["actions"] and row["actions"][0] not in ("ask", "hand_over")]
    shown = [row for row in plans if row["sure"] >= limit]
    wrong = sum(outcome(row["actions"], cases[row["id"]]["accept"]) != "right" for row in shown)
    return len(shown), wrong, len(plans) - len(shown)


def main(path):
    cases = {case["id"]: case for case in load(ROOT / "cases" / "requests.json")}
    saved = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = [row for row in saved["replies"] if row["run"] == 1]
    print(saved["model"])
    print("limit   plans shown   wrong   held back")
    for limit in (0, 0.2, 0.4, 0.6, 0.8, 0.9, 0.95, 0.99, 0.999):
        shown, wrong, held = at_limit(rows, cases, limit)
        print(f"{limit:5}   {shown:11}   {wrong:5}   {held:9}")


if __name__ == "__main__":
    main(sys.argv[1])
