"""From the actions somebody wants to a plan in order. No model is used here."""

from shopdesk.catalog import CATALOG


def make_plan(actions, has, catalog=CATALOG):
    """Return {"steps": [...]} in a safe order, or {"question": ..., "options": [...]}.

    actions: names such as "add_shop" and "remove_website".
    has: the capabilities that the workspace has now.
    """
    wanted = [a.removeprefix("add_") for a in actions if a.startswith("add_")]
    unwanted = [a.removeprefix("remove_") for a in actions if a.startswith("remove_")]
    both = [name for name in wanted if name in unwanted]
    if both:
        return {"question": f"Do you want to add or remove {both[0]}?", "options": [f"add_{both[0]}", f"remove_{both[0]}"]}

    steps, there = [], set(has)
    for name in unwanted:
        if name not in there:
            continue
        for other in sorted(there - set(unwanted)):
            if name in catalog[other]["needs"]:
                return {"question": f"{other} needs {name}. Remove both?", "options": [f"remove_{other}"]}
            for need in catalog[other]["needs"]:
                if isinstance(need, list) and name in need and not (set(need) & (there - set(unwanted))):
                    return {"question": f"{other} needs {name}. Remove both?", "options": [f"remove_{other}"]}
    # What needs others goes first, so that nothing is ever left without its needs.
    for name in reversed(in_order(catalog)):
        if name in unwanted and name in there:
            steps.append(f"remove_{name}")
            there.discard(name)

    def add(name):
        if name in there:
            return None
        for need in catalog[name]["needs"]:
            if isinstance(need, list):
                if there & set(need):
                    continue
                chosen = [option for option in need if option in wanted]
                if not chosen:
                    return {"question": f"{name} needs {' or '.join(need)}. Which do you want?", "options": [f"add_{option}" for option in need]}
                need = chosen[0]
            problem = add(need)
            if problem:
                return problem
        there.add(name)
        steps.append(f"add_{name}")
        return None

    for name in wanted:
        if name in unwanted:
            continue
        problem = add(name)
        if problem:
            return problem
    broken = [name for name in unwanted if name in there]
    if broken:
        return {"question": f"What you want to add needs {broken[0]}. Keep it?", "options": [f"add_{broken[0]}"]}
    return {"steps": steps}


def in_order(catalog=CATALOG):
    """All names, each one after everything it can need."""
    done = []

    def visit(name):
        if name in done:
            return
        for need in catalog[name]["needs"]:
            for one in need if isinstance(need, list) else [need]:
                visit(one)
        done.append(name)

    for name in catalog:
        visit(name)
    return done
