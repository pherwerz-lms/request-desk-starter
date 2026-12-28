"""One business's workspace: what it has, and how that changes."""

from shopdesk.catalog import CATALOG


class ShopdeskError(Exception):
    """A step that cannot be done. The text is meant for the owner."""


class Workspace:
    def __init__(self, has=()):
        self.has = set(has)

    def missing(self, name):
        """What this capability still needs. A choice is shown as 'products or services'."""
        found = []
        for need in CATALOG[name]["needs"]:
            options = need if isinstance(need, list) else [need]
            if not self.has & set(options):
                found.append(" or ".join(options))
        return found

    def add(self, name):
        if name not in CATALOG:
            raise ShopdeskError(f"Shopdesk has nothing called {name}.")
        if self.missing(name):
            raise ShopdeskError(f"{name} needs {', '.join(self.missing(name))} first.")
        self.has.add(name)

    def remove(self, name):
        if name not in self.has:
            raise ShopdeskError(f"The workspace has no {name}.")
        rest = Workspace(self.has - {name})
        for other in sorted(rest.has):
            if rest.missing(other):
                raise ShopdeskError(f"{other} still needs {name}.")
        self.has.discard(name)

    def run(self, steps):
        """Do the steps in order. Return the steps that undo them, in order."""
        undo = []
        for step in steps:
            verb, name = step.split("_", 1)
            if verb == "add" and name not in self.has:
                self.add(name)
                undo.insert(0, f"remove_{name}")
            elif verb == "remove":
                self.remove(name)
                undo.insert(0, f"add_{name}")
        return undo
