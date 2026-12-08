
"""流式 Pearson 相关系数。

做法：逐元素 Welford 在线累积，且相对第一个观测点做平移
（u=x-x0, v=y-y0）。平移不改变相关系数，却能让 offset 类
大均值小抖动的数据避开灾难性抵消。

关键性质：更新只按元素到达顺序逐对进行，分块边界不参与任何
算术，所以同一批数据无论怎么切分，结果逐位相同。
"""

import math

_STATS = {"visits": 0, "peak": 0}


def reset_stats():
    _STATS["visits"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def corr(chunks):
    """chunks: 依次到达的 (x, y) 数值对块。返回相关系数（浮点）。

    每个数值对只解包访问一次；累积状态为 O(1) 标量，不随流增长。
    """
    n = 0
    x0 = y0 = 0.0
    mu_u = mu_v = 0.0      # 平移后样本均值
    m2_u = m2_v = 0.0      # 平移后的离差平方和
    cov = 0.0              # 平移后的交叉离差和
    peak = 0

    for chunk in chunks:
        m = len(chunk)
        if m > peak:
            peak = m
        for x, y in chunk:
            _STATS["visits"] += 1
            if n == 0:
                # 首点作为平移原点；此后 u/v 都围绕 0 附近取值
                x0 = float(x)
                y0 = float(y)
                u = v = 0.0
            else:
                u = float(x) - x0
                v = float(y) - y0
            n += 1
            dx = u - mu_u
            dy = v - mu_v
            mu_u += dx / n
            mu_v += dy / n
            # Welford：用更新后的均值回填，保证单遍且数值稳定
            m2_u += dx * (u - mu_u)
            m2_v += dy * (v - mu_v)
            cov += dx * (v - mu_v)

    _STATS["peak"] = peak

    if n == 0:
        return 0.0
    # 任一维度没有方差（整段恒定）时相关系数无定义，约定给 0
    if not (m2_u > 0.0 and m2_v > 0.0):
        return 0.0
    r = cov / math.sqrt(m2_u * m2_v)
    # 任何输入下都必须给出有限值：溢出/非有限输入的兜底
    if not math.isfinite(r):
        return 0.0
    # 浮点舍入可能把本应 ±1 的值微微推出边界，夹回 [-1, 1]
    if r > 1.0:
        return 1.0
    if r < -1.0:
        return -1.0
    return r
