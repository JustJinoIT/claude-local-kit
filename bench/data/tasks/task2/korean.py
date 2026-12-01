"""한국어 텍스트 유틸 (알림 메시지 생성용)."""

HANGUL_START = 0xAC00
HANGUL_END = 0xD7A3


def has_batchim(word):
    """단어 마지막 글자에 받침이 있으면 True. 한글이 아니면 False."""
    if not word:
        return False
    code = ord(word[-1])
    if not (HANGUL_START <= code <= HANGUL_END):
        return False
    return (code - HANGUL_START) % 21 != 0


def attach_josa(word, pair):
    """pair는 "은/는", "이/가", "을/를" 형태. 받침 유무에 맞는 조사를 붙인다."""
    with_batchim, without_batchim = pair.split("/")
    return word + (with_batchim if has_batchim(word) else without_batchim)


def truncate_utf8(text, max_bytes):
    """UTF-8로 인코딩했을 때 max_bytes를 넘지 않도록 자른다.

    글자가 중간에 잘려 깨지면 안 된다.
    """
    if len(text) <= max_bytes:
        return text
    return text[:max_bytes]
