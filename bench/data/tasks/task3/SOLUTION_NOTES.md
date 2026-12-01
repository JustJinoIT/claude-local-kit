# task3 — dict/list mutation (2 files)

1. `config.py` `merge_config`: `result = base` aliases base, so base (and the module-level DEFAULTS, including nested dicts) is mutated. Fix: `result = dict(base)` (shallow copy is enough because nested dicts are replaced by the recursive call's new dict; `copy.deepcopy(base)` also fine).
2. `tags.py` `add_tag`: mutable default argument `tags=[]` is shared across calls. Fix: `tags=None` -> `tags = [] if tags is None else list(tags)` (or create a new list).

Failing before fix: test_merge_does_not_mutate_base, test_user_configs_are_independent, test_add_tag_fresh_list_each_call (3 of 5).
