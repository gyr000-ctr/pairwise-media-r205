
"""最近邻查询（现象：逐对比较慢，索引没法复用）。"""

_STATS = {"index": 0, "cands": 0}


def reset_stats():
    _STATS["index"] = 0
    _STATS["cands"] = 0


def stats():
    return dict(_STATS)


def prepare(points):
    """把点集变成可复用的查询句柄。"""
    raise NotImplementedError


def search(handle, queries, k=1):
    """返回每条查询最近的 k 个点的下标。"""
    raise NotImplementedError
