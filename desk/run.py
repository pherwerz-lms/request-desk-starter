"""Run the requests through a model and save every reply.

    uv run python -m desk.run --model qwen3.5:2b --cases cases/requests.json --runs 3 --out runs/my-run.json
"""

import argparse
import json
import time
from pathlib import Path

from desk.model import ask_model, call
from desk.score import OUTCOMES, count, outcome

ROOT = Path(__file__).resolve().parent.parent


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def digest_of(model):
    for entry in call("/api/tags")["models"]:
        if entry["name"] == model:
            return entry["digest"]
    raise SystemExit(f"The model {model} is not on this server. Run: ollama pull {model}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--cases", default="cases/requests.json")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--temperature", type=float, default=0.3)
    parser.add_argument("--out", required=True)
    parser.add_argument("--show-wrong", action="store_true")
    args = parser.parse_args()

    cases, places = load(args.cases), load(ROOT / "cases" / "workspaces.json")
    by_id = {case["id"]: case for case in cases}
    saved = {
        "model": args.model,
        "digest": digest_of(args.model),
        "server": call("/api/version")["version"],
        "date": time.strftime("%Y-%m-%d"),
        "temperature": args.temperature,
        "replies": [],
    }
    # Load the model first, so that no request pays for it.
    ask_model(args.model, "hello", [], timeout=600)
    for run in range(1, args.runs + 1):
        rows = []
        for case in cases:
            got = ask_model(args.model, case["text"], places[case["workspace"]], seed=run, temperature=args.temperature)
            rows.append({"run": run, "id": case["id"], **got})
            if args.show_wrong and outcome(got["actions"], case["accept"]) != "right":
                print(run, case["id"], outcome(got["actions"], case["accept"]), "|", case["text"], "|", got["reply"], got["sure"])
        saved["replies"] += rows
        totals, times = count(rows, by_id), sorted(row["seconds"] for row in rows)
        print(f"run {run}:", ", ".join(f"{totals[name]} {name}" for name in OUTCOMES), f"| median {times[len(times) // 2]} s, slowest {times[-1]} s")
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(saved, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
