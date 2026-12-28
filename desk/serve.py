"""The product's side: a small web server that asks the model and shows a plan. It changes nothing.

    POST /plan   {"text": "...", "has": ["website"]}
    GET  /health
"""

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from desk.model import ask_model
from desk.router import route
from settings import LIMIT, MODEL, MOST_WAITING, TIMEOUT
from shopdesk.catalog import CATALOG

places = threading.BoundedSemaphore(MOST_WAITING)


def plan(text, has):
    if not places.acquire(blocking=False):
        return {"by": "form", "reason": "too many requests at once", "to": "form"}
    try:
        return route(text, has, lambda t, h: ask_model(MODEL, t, h, timeout=TIMEOUT), LIMIT)
    finally:
        places.release()


def warm_up():
    """Load the model and let it read the fixed part of the prompt, before the first owner asks."""
    try:
        ask_model(MODEL, "hello", [], timeout=300)
        print("model is ready")
    except OSError:
        print("model is not there yet")


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.send(200, {"status": "ok"}) if self.path == "/health" else self.send(404, {"error": "not found"})

    def do_POST(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            text, has = body["text"], body.get("has", [])
            assert isinstance(text, str) and 0 < len(text) <= 500 and set(has) <= set(CATALOG)
        except (ValueError, KeyError, TypeError, AssertionError):
            return self.send(400, {"error": "send a text of at most 500 characters, and the parts the workspace has"})
        start = time.perf_counter()
        got = plan(text, has)
        # The log says what was decided and why. It does not hold the owner's words.
        print(json.dumps({"by": got["by"], "reason": got["reason"], "seconds": round(time.perf_counter() - start, 1)}))
        self.send(200, got)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    threading.Thread(target=warm_up, daemon=True).start()
    print("desk is ready")
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
