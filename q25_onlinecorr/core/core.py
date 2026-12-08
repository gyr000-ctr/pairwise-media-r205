
"""流式相关系数（现象：恒定段除零、换分块就漂）。"""

_STATS = {"visits": 0, "peak": 0}


def reset_stats():
    _STATS["visits"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def corr(chunks):
    """chunks: 依次到达的数值对块。返回相关系数（浮点）。"""
    raise NotImplementedError
