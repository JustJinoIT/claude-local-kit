"""게시글 태그 관리."""


def add_tag(tag, tags=[]):
    """tags 리스트에 tag를 추가한 리스트를 돌려준다. 중복은 추가하지 않는다."""
    if tag not in tags:
        tags.append(tag)
    return tags
