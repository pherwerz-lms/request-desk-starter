"""Does the start of a long conversation still arrive? Tested with two window sizes.

    uv run python -m desk.window
"""

import urllib.error

from desk.model import call
from settings import MODEL

NOTES = "\n".join(f"Note {day}: the shop sold {day % 7 + 1} cakes on day {day}." for day in range(1, 91))
QUESTION = "The other word is OBSIDIAN. Which two words were you told? Answer with the two words only."
CONVERSATION = [
    {"role": "user", "content": "The password word is TAMARIND. Remember it."},
    {"role": "assistant", "content": "OK."},
    {"role": "user", "content": NOTES},
    {"role": "assistant", "content": "OK."},
    {"role": "user", "content": QUESTION},
]
ONE_MESSAGE = [{"role": "user", "content": f"The password word is TAMARIND. Remember it.\n{NOTES}\n{QUESTION}"}]


def main():
    for name, messages in (("conversation", CONVERSATION), ("one message", ONE_MESSAGE)):
        for size in (4096, 1024):
            body = {"model": MODEL, "messages": messages, "stream": False, "options": {"num_ctx": size, "num_predict": 20, "temperature": 0}}
            try:
                answer = call("/api/chat", body)
                kept = "TAMARIND arrived" if "TAMARIND" in answer["message"]["content"].upper() else "TAMARIND is lost"
                print(f"{name}, window {size}: {answer['prompt_eval_count']} tokens read, {kept}")
            except urllib.error.HTTPError as error:
                print(f"{name}, window {size}: refused with {error.code}")


if __name__ == "__main__":
    main()
