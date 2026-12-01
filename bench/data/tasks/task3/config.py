"""기본 설정과 사용자 설정을 합친다."""

DEFAULTS = {
    "theme": "light",
    "notify": {"email": True, "push": False},
    "plugins": ["core"],
}


def merge_config(base, override):
    """base에 override를 덮어쓴 새 설정을 돌려준다. 중첩 dict는 재귀적으로 합친다.

    base와 override는 절대 바뀌면 안 된다.
    """
    result = base
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge_config(result[key], value)
        else:
            result[key] = value
    return result


def user_config(override):
    return merge_config(DEFAULTS, override)
