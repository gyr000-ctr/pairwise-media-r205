
"""无偏样本方差（现象：小样本偏小、大坐标下更糟）。"""

_STATS = {"visits": 0, "peak": 0}


def reset_stats():
    _STATS["visits"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def sample_var(chunks):
    """chunks: 依次到达的数值块。返回无偏样本方差。"""
    raise NotImplementedError
