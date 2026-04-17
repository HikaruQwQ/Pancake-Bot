import os


def get_env(name, default=None):
    return os.getenv(name, default)


def get_env_int(name, default=None):
    value = os.getenv(name)
    if value is None or value == "":
        return default
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"{name} 的整数值无效") from exc


def require_env(name):
    value = os.getenv(name)
    if value is None or value == "":
        raise RuntimeError(f"缺少必需的环境变量：{name}")
    return value
