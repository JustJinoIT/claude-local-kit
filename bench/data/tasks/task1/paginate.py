"""게시판 목록 페이지네이션 유틸."""


def total_pages(total_items, per_page):
    """전체 아이템 수와 페이지당 개수로 전체 페이지 수를 계산한다.

    아이템이 0개여도 빈 페이지 1개는 보여준다.
    """
    if per_page <= 0:
        raise ValueError("per_page must be positive")
    if total_items == 0:
        return 1
    return total_items // per_page


def get_page(items, page, per_page):
    """1부터 시작하는 page 번호에 해당하는 아이템 목록을 돌려준다.

    범위를 벗어난 페이지는 빈 리스트.
    """
    if page < 1:
        return []
    start = page * per_page
    end = start + per_page
    return items[start:end]
