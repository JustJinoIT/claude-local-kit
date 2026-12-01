# task4 — missing function + wrong condition (2 files)

1. `inventory.py`: `total_by_category(lines)` does not exist (ImportError at collection, so every test errors). Implement: iterate lines, `parse_line`, skip None, sum qty per category into a dict.
2. `report.py` `low_stock`: docstring says "threshold 이하" (<=) but code uses `qty < threshold`. Fix: `qty <= threshold`.

Failing before fix: all 5 (collection ImportError). After only adding the function, test_low_stock_includes_threshold still fails.
