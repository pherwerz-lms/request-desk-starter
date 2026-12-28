"""Two saved runs side by side: which requests got better, and which got worse?

    uv run python -m desk.compare runs/old.json runs/new.json
"""

import sys

from desk.run import ROOT, load
from desk.score import count, outcome


def changes(old, new, cases):
    """Returns [(id, outcome before, outcome after)] for the requests where only one of the two was right."""
    before = {row["id"]: outcome(row["actions"], cases[row["id"]]["accept"]) for row in old}
    after = {row["id"]: outcome(row["actions"], cases[row["id"]]["accept"]) for row in new}
    return [(name, before[name], after[name]) for name in cases if (before[name] == "right") != (after[name] == "right")]


def main(old_path, new_path):
    cases = {case["id"]: case for case in load(ROOT / "cases" / "requests.json")}
    runs = []
    for path in (old_path, new_path):
        saved = load(path)
        rows = [row for row in saved["replies"] if row["run"] == 1]
        runs.append(rows)
        print(f"{saved['model']} ({saved['digest'][:12]}):", ", ".join(f"{number} {name}" for name, number in count(rows, cases).items()))
    for title, wanted in (("better", "right"), ("worse", None)):
        for name, before, after in changes(*runs, cases):
            if (after == "right") == (wanted == "right"):
                print(f"{title:6}  {name}  {before} -> {after}: {cases[name]['text']}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
