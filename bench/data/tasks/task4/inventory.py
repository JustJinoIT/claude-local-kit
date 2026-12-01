"""재고 CSV 줄 파싱. 형식: 상품명,카테고리,수량"""


def parse_line(line):
    """한 줄을 (name, category, qty) 튜플로. 빈 줄이나 # 주석은 None."""
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    name, category, qty = [part.strip() for part in line.split(",")]
    return name, category, int(qty)
