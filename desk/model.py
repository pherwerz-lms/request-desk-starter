"""Talk to a model server on this computer. Only the standard library is used."""

import json
import math
import os
import urllib.request

from desk.prompt import build_messages
from desk.reply import SCHEMA, read_reply

URL = os.environ.get("MODEL_URL", "http://127.0.0.1:11435")
THREADS = int(os.environ.get("MODEL_THREADS", "0"))  # 0: the server decides


def call(path, body=None, timeout=120):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(URL + path, data, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as answer:
        return json.load(answer)


def request_body(model, text, has, seed=1, temperature=0.3, num_ctx=2048):
    return {
        "model": model,
        "messages": build_messages(text, has),
        "format": SCHEMA,
        "think": False,
        "stream": False,
        "logprobs": True,
        "options": {"num_ctx": num_ctx, "num_predict": 80, "temperature": temperature, "presence_penalty": 0, "seed": seed, **({"num_thread": THREADS} if THREADS else {})},
    }


def how_sure(logprobs):
    """The probability of the action names together, from 0 to 1.

    The server reports what the model thought before the schema was applied.
    So the forced signs in front, such as {"actions": [, say nothing. They are left out.
    """
    before, total, counted = "", 0.0, False
    for entry in logprobs:
        if '["' in before.replace(" ", ""):
            total, counted = total + entry["logprob"], True
        before += entry["token"]
    return round(math.exp(total), 4) if counted else None


def ask_model(model, text, has, **options):
    """One request. Returns the actions (None if the reply is bad) and what was measured."""
    timeout = options.pop("timeout", 120)
    answer = call("/api/chat", request_body(model, text, has, **options), timeout)
    raw = answer["message"]["content"]
    actions, problem = read_reply(raw)
    return {
        "reply": raw,
        "actions": actions,
        "problem": problem,
        "sure": how_sure(answer.get("logprobs") or []),
        "seconds": round(answer["total_duration"] / 1e9, 2),
        "load_seconds": round(answer.get("load_duration", 0) / 1e9, 2),
        "tokens_in": answer.get("prompt_eval_count", 0),
        "tokens_cached": answer.get("prompt_eval_cached_count", 0),
        "tokens_out": answer.get("eval_count", 0),
    }
