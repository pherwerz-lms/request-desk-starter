"""The shape of a reply, and the checks that the shape cannot make."""

import json

from shopdesk.catalog import CATALOG

ALONE = ("ask", "hand_over")
ACTIONS = [f"{verb}_{name}" for verb in ("add", "remove") for name in CATALOG]

SCHEMA = {
    "type": "object",
    "properties": {
        "actions": {"type": "array", "items": {"type": "string", "enum": [*ACTIONS, *ALONE]}, "minItems": 1, "maxItems": 4},
    },
    "required": ["actions"],
    "additionalProperties": False,
}


def read_reply(text):
    """Return (actions, None), or (None, what is wrong)."""
    try:
        actions = json.loads(text)["actions"]
    except (ValueError, KeyError, TypeError):
        return None, "not the agreed JSON"
    if not isinstance(actions, list) or not actions:
        return None, "no actions"
    unknown = [a for a in actions if a not in ACTIONS and a not in ALONE]
    if unknown:
        return None, f"unknown action {unknown[0]}"
    if len(set(actions)) != len(actions):
        return None, "the same action twice"
    if len(actions) > 1 and any(a in ALONE for a in actions):
        return None, "ask and hand_over must stand alone"
    names = [a.split("_", 1)[1] for a in actions if a not in ALONE]
    if len(set(names)) != len(names):
        return None, "adds and removes the same part"
    return actions, None
