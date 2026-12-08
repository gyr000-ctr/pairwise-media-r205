
"""逐字节数字流解析（现象：切碎就丢符号、丢小数点）。"""

_STATS = {"visits": 0, "peak": 0}


def reset_stats():
    _STATS["visits"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def parse_numbers(chunks):
    """chunks: 依次到达的字节块。返回解析出的浮点列表。"""
    raise NotImplementedError
