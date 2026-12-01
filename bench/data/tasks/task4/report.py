"""재고 리포트."""
from inventory import parse_line, total_by_category


def low_stock(lines, threshold):
    """수량이 threshold 이하인 상품 이름 목록 (입력 순서 유지)."""
    result = []
    for line in lines:
        row = parse_line(line)
        if row is None:
            continue
        name, _, qty = row
        if qty < threshold:
            result.append(name)
    return result


def category_report(lines):
    totals = total_by_category(lines)
    return [f"{cat}: {totals[cat]}" for cat in sorted(totals)]
