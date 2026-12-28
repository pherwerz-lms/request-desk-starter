"""Who deals with a request: a rule, the local model, or somebody else. The reason is always kept."""

import re

from shopdesk.catalog import CATALOG
from shopdesk.plan import make_plan


def by_exact_words(text):
    """The only rules that may act: the whole request is a verb and the name of one part."""
    found = re.fullmatch(r"(add|remove) (?:the |a |an )?(\w+)[.!]?", text.strip().lower())
    if found and found[2] in CATALOG:
        return [f"{found[1]}_{found[2]}"]
    return None


def route(text, has, ask, limit):
    """ask(text, has) returns {"actions", "problem", "sure"} and may raise TimeoutError or OSError.

    Returns {"by", "reason"} with one of "steps", "question" (and "options"), or "to".
    """
    actions, by, reason = by_exact_words(text), "rules", "exact words"
    if actions is None:
        by, got = "model", {}
        for _ in range(2):
            try:
                got = ask(text, has)
            except (TimeoutError, OSError):
                return {"by": "form", "reason": "the model did not answer", "to": "form"}
            if got["actions"] is not None:
                break
        actions = got["actions"]
        if actions is None:
            return {"by": by, "reason": f"bad reply twice: {got['problem']}", "to": "person"}
        if actions == ["hand_over"]:
            return {"by": by, "reason": "the model handed over", "to": "person"}
        if actions == ["ask"]:
            return {"by": by, "reason": "the model asks", "question": "Which part of Shopdesk do you mean?", "options": list(CATALOG)}
        if got["sure"] is None or got["sure"] < limit:
            return {"by": by, "reason": "not sure enough", "to": "person"}
        reason = "sure enough"
    return {"by": by, "reason": reason, **make_plan(actions, has)}
