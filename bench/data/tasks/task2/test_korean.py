from korean import attach_josa, truncate_utf8


def test_josa_with_batchim():
    assert attach_josa("사람", "은/는") == "사람은"
    assert attach_josa("책", "이/가") == "책이"


def test_josa_without_batchim():
    assert attach_josa("사과", "을/를") == "사과를"
    assert attach_josa("나무", "이/가") == "나무가"


def test_josa_various_words():
    assert attach_josa("강", "은/는") == "강은"
    assert attach_josa("고양이", "은/는") == "고양이는"
    assert attach_josa("밥", "을/를") == "밥을"


def test_truncate_ascii():
    assert truncate_utf8("hello world", 5) == "hello"


def test_truncate_korean_fits_bytes():
    result = truncate_utf8("안녕하세요", 7)
    assert result == "안녕"
    assert len(result.encode("utf-8")) <= 7


def test_truncate_short_text_unchanged():
    assert truncate_utf8("가나", 6) == "가나"
