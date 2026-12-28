import json

from desk.prompt import build_messages, fixed_part
from desk.reply import read_reply
from desk.rules import by_rules
from desk.score import count, outcome


def test_rules_answer_only_when_sure():
    assert by_rules("set up a shop for me") == ["add_shop"]
    assert by_rules("remove the newsletter") == ["remove_newsletter"]
    assert by_rules("make it better") is None
    assert by_rules("add a shop and a newsletter") is None


def test_the_prompt_starts_the_same_for_everybody():
    one, two = build_messages("a", []), build_messages("b", ["website"])
    assert one[0] == two[0] == {"role": "system", "content": fixed_part()}
    assert "website" in two[1]["content"] and "nothing yet" in one[1]["content"]


def test_replies_are_checked():
    def read(*actions):
        return read_reply(json.dumps({"actions": list(actions)}))

    assert read("add_shop") == (["add_shop"], None)
    for bad in (["add_blog"], ["ask", "add_shop"], ["add_shop", "add_shop"], ["add_shop", "remove_shop"], []):
        actions, problem = read(*bad)
        assert actions is None and problem
    assert read_reply('{"actions": ["add_sh')[0] is None


def test_outcomes_are_kept_apart():
    accept = [["add_shop"], ["add_shop", "add_products"]]
    assert outcome(["add_products", "add_shop"], accept) == "right"
    assert outcome(["ask"], accept) == "needless question"
    assert outcome(["hand_over"], accept) == "needless hand-over"
    assert outcome(["add_website"], accept) == "wrong action"
    assert outcome(None, accept) == "bad reply"
    assert outcome(["add_website"], [["ask"]]) == "wrong action"
    assert count([{"id": "a", "actions": ["ask"]}], {"a": {"accept": [["ask"]]}})["right"] == 1


def test_the_router():
    from desk.router import by_exact_words, route

    def model(*replies):
        left = list(replies)
        return lambda text, has: left.pop(0)

    def never(text, has):
        raise AssertionError("the model should not be asked")

    def slow(text, has):
        raise TimeoutError

    good = {"actions": ["add_shop"], "problem": None, "sure": 0.97}
    bad = {"actions": None, "problem": "no actions", "sure": 0.9}
    assert by_exact_words("Add a newsletter!") == ["add_newsletter"] and by_exact_words("add my shop to TikTok") is None
    assert route("add the website", [], never, 0.9) == {"by": "rules", "reason": "exact words", "steps": ["add_website"]}
    assert route("a shop", ["products"], model(bad, good), 0.9)["steps"] == ["add_website", "add_orders", "add_shop"]
    assert route("a shop", [], model(good), 0.9)["options"] == ["add_products", "add_services"]
    assert route("a shop", [], model(bad, bad), 0.9)["to"] == "person"
    assert route("a shop", [], model({**good, "sure": 0.5}), 0.9)["reason"] == "not sure enough"
    assert route("a shop", [], slow, 0.9)["to"] == "form"
