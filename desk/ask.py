"""One request from the command line: the model's reply, the check, and the plan. Nothing is changed.

    uv run python -m desk.ask "set up a shop for me" --has website products
"""

import argparse

from desk.model import ask_model
from settings import MODEL
from shopdesk.catalog import CATALOG
from shopdesk.plan import make_plan


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("text")
    parser.add_argument("--has", nargs="*", default=[], choices=list(CATALOG))
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--numbers", action="store_true", help="show tokens, time and certainty too")
    args = parser.parse_args()

    got = ask_model(args.model, args.text, args.has)
    print("reply:", got["reply"])
    print("check:", got["problem"] or "fine")
    if got["actions"] in (["ask"], ["hand_over"]):
        print("no plan:", "ask the owner" if got["actions"] == ["ask"] else "hand over")
    elif got["actions"]:
        plan = make_plan(got["actions"], args.has)
        print("plan:", ", ".join(plan["steps"]) or "nothing to do") if "steps" in plan else print("question:", plan["question"])
    if args.numbers:
        print(f"sure {got['sure']}, {got['seconds']} s, tokens in {got['tokens_in']} ({got['tokens_cached']} from the cache), out {got['tokens_out']}")


if __name__ == "__main__":
    main()
