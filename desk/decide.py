"""The same requests through a decision model. It writes nothing: it gives each choice a probability.

    uv run python -m desk.decide --model tev1:0.8b-q8_0 --out runs/tev1.json
"""

import argparse
import json
import time
from pathlib import Path

from desk.model import call
from desk.run import ROOT, digest_of, load
from desk.score import OUTCOMES, count
from shopdesk.catalog import CATALOG

CHOICES = {
    **{f"add_{name}": f"The owner wants this: {entry['for']}" for name, entry in CATALOG.items()},
    **{f"remove_{name}": f"The owner wants to get rid of this: {entry['for']}" for name, entry in CATALOG.items()},
    "ask": "It is not clear which part of Shopdesk is meant",
    "hand_over": "Something that Shopdesk cannot do: advice, other companies' services, other people's data",
}


def decide(model, text, has):
    question = {"type": "choice", "instructions": "What does the owner of the business ask for?", "criteria": CHOICES}
    state = {"the workspace has": sorted(has), "request": text}
    start = time.perf_counter()
    answer = call("/v1/systemone", {"model": model, "state": state, "questions": {"action": question}})["answers"]["action"]
    return {"actions": [answer["choice"]], "sure": round(answer["probabilities"][answer["choice"]], 4), "seconds": round(time.perf_counter() - start, 2)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--cases", default="cases/requests.json")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    cases, places = load(args.cases), load(ROOT / "cases" / "workspaces.json")
    decide(args.model, "hello", [])
    rows = [{"run": 1, "id": case["id"], **decide(args.model, case["text"], places[case["workspace"]])} for case in cases]
    totals, times = count(rows, {case["id"]: case for case in cases}), sorted(row["seconds"] for row in rows)
    print(", ".join(f"{totals[name]} {name}" for name in OUTCOMES), f"| median {times[len(times) // 2]} s, slowest {times[-1]} s")
    saved = {"model": args.model, "digest": digest_of(args.model), "server": call("/api/version")["version"], "date": time.strftime("%Y-%m-%d"), "replies": rows}
    Path(args.out).write_text(json.dumps(saved, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
