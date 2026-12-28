"""Several people at once: how long does each one wait?

    uv run python -m desk.load --model qwen3:4b-instruct-2507-q4_K_M
"""

import argparse
import time
import urllib.error
from concurrent.futures import ThreadPoolExecutor

from desk.model import ask_model

TEXTS = ["add invoices", "I want a newsletter", "website please", "count my stock", "let people book a time",
         "take card payments", "a price list for my cakes", "remove the bookings"]


def one(model, text):
    start = time.perf_counter()
    try:
        ask_model(model, text, ["services", "bookings"])
        return "answered", time.perf_counter() - start
    except urllib.error.HTTPError as error:
        return f"refused with {error.code}", time.perf_counter() - start


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--people", type=int, nargs="+", default=[1, 2, 4, 8])
    args = parser.parse_args()
    one(args.model, "hello")
    for people in args.people:
        with ThreadPoolExecutor(people) as pool:
            got = list(pool.map(lambda n: one(args.model, TEXTS[n % len(TEXTS)]), range(people)))
        times = sorted(seconds for state, seconds in got if state == "answered")
        refused = sum(state != "answered" for state, _ in got)
        print(f"{people:2} at once: first after {times[0]:4.1f} s, last after {times[-1]:4.1f} s, refused {refused}")


if __name__ == "__main__":
    main()
