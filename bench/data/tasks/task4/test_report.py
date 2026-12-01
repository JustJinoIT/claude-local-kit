from inventory import total_by_category
from report import category_report, low_stock

LINES = [
    "# 상품명,카테고리,수량",
    "사과,과일,5",
    "바나나,과일,3",
    "",
    "우유,유제품,10",
    "치즈,유제품,2",
]


def test_total_by_category():
    assert total_by_category(LINES) == {"과일": 8, "유제품": 12}


def test_total_by_category_empty():
    assert total_by_category([]) == {}
    assert total_by_category(["# only comment", "  "]) == {}


def test_low_stock_includes_threshold():
    assert low_stock(LINES, 3) == ["바나나", "치즈"]


def test_low_stock_none():
    assert low_stock(LINES, 1) == []


def test_category_report():
    assert category_report(LINES) == ["과일: 8", "유제품: 12"]
