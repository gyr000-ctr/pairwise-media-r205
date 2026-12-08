"""环形归约。

实现要点
--------
* 归约阶段：一个累加令牌沿环从节点 0 传到节点 n-1，逐站吸收局部向量，
  共 n-1 轮；分发阶段再把同一个结果沿环传回其余节点，共 n-1 轮。
  每轮至多一个节点发送、一个节点接收，总轮数与总消息数均为 2(n-1)。
* 数值：令牌里保存每列的 double-double 表示 ``(hi, lo)``。每一步都用
  无误差的 TwoSum 把新值并入，残差累积到 ``lo``，因此极端的量级悬殊
  与相消（例如 1e16 + 1 - 1e16 + 2）也不会像普通浮点串行累加那样丢位。
  工作缓冲区始终只有 2 个向量长度。
* 所有节点拿到的都是归约结束后同一个令牌的值，逐位相同；起始节点改变
  只改变求和顺序，double-double 的误差远小于 1e-9 的容差。
"""

import math

_STATS = {"rounds": 0, "msgs": 0, "peak": 0}


def reset_stats():
    _STATS["rounds"] = 0
    _STATS["msgs"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def _two_sum(a, b):
    """a + b 的无误差变换：返回 (s, e)，其中 s + e == a + b（精确）。"""
    s = a + b
    bb = s - a
    e = (a - (s - bb)) + (b - bb)
    return s, e


def _quick_two_sum(a, b):
    """在 |a| >= |b| 时快速重规格化。"""
    s = a + b
    return s, b - (s - a)


def _dd_add(hi, lo, x):
    """把 double x 累加到 double-double (hi, lo) 上。"""
    s, e = _two_sum(hi, x)
    e += lo
    return _quick_two_sum(s, e)


def allreduce(parts):
    """parts: 各节点的局部向量。返回每个节点最终应拿到的向量。

    返回列表中每个节点的值逐位相同；长度为 0 的输入返回空列表。
    """
    n = len(parts)
    if n == 0:
        return []
    dim = len(parts[0])
    if n == 1:
        return [list(parts[0])]

    # ---- 归约阶段：节点 0 -> 1 -> ... -> n-1，令牌吸收每站的局部向量 ----
    hi = [float(x) for x in parts[0]]
    lo = [0.0] * dim
    for k in range(1, n):
        _STATS["rounds"] += 1
        _STATS["msgs"] += 1
        _STATS["peak"] = max(_STATS["peak"], 2 * dim)
        vec = parts[k]
        for i in range(dim):
            hi[i], lo[i] = _dd_add(hi[i], lo[i], vec[i])

    # 令牌当前保存的是精确到 double-double 的总和，换成最终浮点向量。
    result = [math.fsum((hi[i], lo[i])) for i in range(dim)]

    # ---- 分发阶段：同一结果沿环传回，所有节点拿到完全相同的值 ----
    for _ in range(1, n):
        _STATS["rounds"] += 1
        _STATS["msgs"] += 1
        _STATS["peak"] = max(_STATS["peak"], 2 * dim)

    return [list(result) for _ in range(n)]
