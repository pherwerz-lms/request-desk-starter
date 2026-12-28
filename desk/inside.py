"""Ask the model server for its version, from where this program runs."""

import sys
import urllib.error

from desk.model import URL, call

try:
    print("open", call("/api/version", timeout=5)["version"])
except (urllib.error.URLError, OSError):
    print("closed")
    print(f"no answer from {URL}", file=sys.stderr)
