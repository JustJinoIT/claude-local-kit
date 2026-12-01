# task1 — off-by-one / boundary (2 places, 1 file)

File: `paginate.py`

1. `total_pages`: uses floor division, so a partial last page is dropped (21 items / 10 -> 2). Fix: ceiling division, e.g. `(total_items + per_page - 1) // per_page` or `math.ceil`.
2. `get_page`: page is 1-based but `start = page * per_page` skips the first page. Fix: `start = (page - 1) * per_page`.

Failing before fix: test_total_pages_with_remainder, test_first_page, test_last_partial_page (3 of 6).
