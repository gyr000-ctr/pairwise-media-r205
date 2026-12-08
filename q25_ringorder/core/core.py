
"""环形归约（现象：节点越多、量级越悬殊，越对不上串行结果）。"""

_STATS = {"rounds": 0, "msgs": 0, "peak": 0}


def reset_stats():
    _STATS["rounds"] = 0
    _STATS["msgs"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def allreduce(parts):
    """parts: 各节点的局部向量。返回每个节点最终应拿到的向量。"""
    raise NotImplementedError
