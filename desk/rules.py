"""The version without a model: keywords. It answers only when it is sure."""

import re

WORDS = {
    "website": ["website", "web page", "homepage"],
    "domain": ["domain", "web address"],
    "products": ["products", "price list"],
    "services": ["services"],
    "stock": ["stock"],
    "orders": ["orders"],
    "shop": ["shop", "online store"],
    "bookings": ["bookings", "appointments"],
    "payments": ["card payments", "pay by card"],
    "customers": ["customer list", "list of customers"],
    "invoices": ["invoice", "invoices"],
    "newsletter": ["newsletter"],
}
ADD = ["add", "set up", "start", "create", "make me", "i want", "i need", "take", "open"]
REMOVE = ["remove", "delete", "stop", "get rid of", "turn off"]
LONG = 8  # a longer request says more than its keywords


def has_any(text, phrases):
    return any(re.search(rf"\b{re.escape(p)}\b", text) for p in phrases)


def by_rules(text):
    """Return a list with one action, or None when the rules are not sure."""
    text = text.lower()
    names = [name for name, phrases in WORDS.items() if has_any(text, phrases)]
    adding, removing = has_any(text, ADD), has_any(text, REMOVE)
    if len(names) != 1 or adding == removing or len(text.split()) > LONG:
        return None
    return [("remove_" if removing else "add_") + names[0]]
