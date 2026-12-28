"""The few values that you may want to change."""

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
LIMIT = 0.9        # below this certainty, a plan is not shown. See desk/limit.py
TIMEOUT = 20       # seconds for one try
MOST_WAITING = 4   # so many requests may be with the model or wait for it
