from itertools import permutations

import pytest

from shopdesk.catalog import CATALOG
from shopdesk.plan import in_order, make_plan
from shopdesk.workspace import ShopdeskError, Workspace

ACTIONS = [f"{verb}_{name}" for verb in ("add", "remove") for name in CATALOG]
STORE = ["website", "products", "orders", "shop"]


def test_twelve_parts_with_known_needs():
    assert len(CATALOG) == 12
    for entry in CATALOG.values():
        for need in entry["needs"]:
            assert set(need if isinstance(need, list) else [need]) <= set(CATALOG)


def test_a_shop_asks_what_is_sold():
    got = make_plan(["add_shop"], [])
    assert got["options"] == ["add_products", "add_services"]


def test_a_shop_in_order():
    assert make_plan(["add_shop", "add_products"], []) == {"steps": ["add_website", "add_products", "add_orders", "add_shop"]}
    assert make_plan(["add_shop"], ["website", "services"]) == {"steps": ["add_orders", "add_shop"]}


def test_what_is_needed_is_not_removed_silently():
    assert make_plan(["remove_website"], STORE)["options"] == ["remove_shop"]
    assert make_plan(["remove_website", "remove_shop"], STORE) == {"steps": ["remove_shop", "remove_website"]}


def test_every_plan_runs_and_can_be_undone():
    for has in ([], STORE, ["services", "customers", "bookings"]):
        for size in (1, 2):
            for actions in permutations(ACTIONS, size):
                plan = make_plan(list(actions), has)
                if "steps" in plan:
                    workspace = Workspace(has)
                    undo = workspace.run(plan["steps"])
                    workspace.run(undo)
                    assert workspace.has == set(has)


def test_the_workspace_refuses():
    with pytest.raises(ShopdeskError):
        Workspace().add("shop")
    with pytest.raises(ShopdeskError):
        Workspace(STORE).remove("products")


def test_order_puts_needs_first():
    order = in_order()
    assert order.index("website") < order.index("shop") and order.index("products") < order.index("orders")
