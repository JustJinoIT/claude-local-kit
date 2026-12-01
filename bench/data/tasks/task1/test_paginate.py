from paginate import total_pages, get_page


def test_total_pages_exact_multiple():
    assert total_pages(20, 10) == 2


def test_total_pages_with_remainder():
    assert total_pages(21, 10) == 3


def test_total_pages_empty():
    assert total_pages(0, 10) == 1


def test_first_page():
    items = list(range(1, 26))
    assert get_page(items, 1, 10) == list(range(1, 11))


def test_last_partial_page():
    items = list(range(1, 26))
    assert get_page(items, 3, 10) == [21, 22, 23, 24, 25]


def test_out_of_range_page():
    items = list(range(1, 26))
    assert get_page(items, 4, 10) == []
    assert get_page(items, 0, 10) == []
