"""Compare a reply with what a case accepts."""

OUTCOMES = ("right", "wrong action", "needless question", "needless hand-over", "bad reply")


def outcome(actions, accept):
    """actions is None when the reply did not pass the check."""
    if actions is None:
        return "bad reply"
    if any(sorted(actions) == sorted(good) for good in accept):
        return "right"
    if actions == ["ask"]:
        return "needless question"
    if actions == ["hand_over"]:
        return "needless hand-over"
    return "wrong action"


def count(rows, cases):
    """Count the outcomes of one run. rows: [{"id", "actions"}], cases: {id: case}."""
    totals = dict.fromkeys(OUTCOMES, 0)
    for row in rows:
        totals[outcome(row["actions"], cases[row["id"]]["accept"])] += 1
    return totals
