import copy

from config import DEFAULTS, merge_config, user_config
from tags import add_tag


def test_merge_nested():
    base = {"a": 1, "n": {"x": 1, "y": 2}}
    out = merge_config(base, {"n": {"y": 3}})
    assert out == {"a": 1, "n": {"x": 1, "y": 3}}


def test_merge_does_not_mutate_base():
    base = {"a": 1, "n": {"x": 1, "y": 2}}
    snapshot = copy.deepcopy(base)
    merge_config(base, {"a": 2, "n": {"y": 3}})
    assert base == snapshot


def test_user_configs_are_independent():
    snapshot = copy.deepcopy(DEFAULTS)
    first = user_config({"theme": "dark", "notify": {"push": True}})
    second = user_config({})
    assert first["theme"] == "dark"
    assert second["theme"] == "light"
    assert second["notify"]["push"] is False
    assert DEFAULTS == snapshot


def test_add_tag_fresh_list_each_call():
    assert add_tag("python") == ["python"]
    assert add_tag("rust") == ["rust"]


def test_add_tag_no_duplicates():
    assert add_tag("a", ["a", "b"]) == ["a", "b"]
