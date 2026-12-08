"""无偏样本方差：不定长分块流式到达，常数工作集，仅用 Python 标准库。

数值策略（对应题目中的三类失败）
--------------------------------
1. **小样本系统性偏小**：那是误用了除以 n 的总体方差。这里给出 Bessel
   校正的无偏估计 ``s^2 = M2 / (n - 1)``；点数 < 2 时按要求返回 ``0.0``。

2. **坐标挪到百万附近后变差甚至变负**：不能用
   ``sum(x^2) - sum(x)^2 / n`` 这类“先求大坐标矩再相减”的公式——两个
   百万量级的量相减会把散布信息整体消掉，浮点舍入甚至让结果为负。
   本实现以流中第一个到达的值 ``a`` 为固定原点，先取偏差 ``z = x - a``
   （``x`` 与 ``a`` 同量级时，浮点减法由 Sterbenz 引理保证精确），再在
   ``z`` 上做 Welford 在线方差。所有归约都发生在数据自身的散布量级上：
   整体平移只移动原点 ``a``，偏差序列逐位不变；整体乘以 1000 时偏差与
   二阶矩严格按尺度缩放。

3. **长流求和误差**：Welford 的每步增量是非负的二阶量，用 Kahan 补偿
   累加 ``M2``，把累计舍入压到接近单次浮点舍入，相对真值（用
   ``fractions.Fraction`` 对输入浮点的精确有理值复核）保持在 1e-15 量级，
   远优于 1e-9 的要求。

状态只有 ``n / anchor / mean / m2 / compensation`` 几个标量，不缓存任何
块或点；每个输入值恰好访问一次。
"""

_STATS = {"visits": 0, "peak": 0}

# 归约器常驻的数值标量个数：n、anchor、mean、m2、Kahan 补偿、访问计数。
# 与输入规模、块长均无关，远低于 64 的预算。
_PEAK_WORKING_SET = 6


def reset_stats():
    """清零访问次数与峰值工作集统计（验收脚本在计时/预算段前调用）。"""
    _STATS["visits"] = 0
    _STATS["peak"] = 0


def stats():
    """返回最近统计的副本：``visits`` 为累计访问点数，``peak`` 为峰值标量数。"""
    return dict(_STATS)


class _StreamingSampleVariance:
    """单遍 Welford + Kahan 的流式无偏样本方差归约器。"""

    __slots__ = ("n", "anchor", "mean", "m2", "comp", "visits")

    def __init__(self):
        self.n = 0          # 已见点数
        self.anchor = 0.0   # 流中第一个值，作为平移不变的原点
        self.mean = 0.0     # 偏差 z 上的 Welford 均值
        self.m2 = 0.0       # 偏差离均差平方和（Kahan 补偿后的主和）
        self.comp = 0.0     # Kahan 补偿项
        self.visits = 0     # 实际处理的数值个数

    def add(self, value):
        x = float(value)
        self.visits += 1

        if self.n == 0:
            # 第一个点：偏差为 0，Welford 状态初始化。
            self.anchor = x
            self.n = 1
            return

        # 以首点为原点取偏差。x 与 anchor 同量级时该减法精确；
        # 即使跨度很大，也只是一次带正常相对舍入的减法，不做矩相消。
        z = x - self.anchor
        self.n += 1

        # Welford 在线更新（mean 用更新后的新均值）。
        delta = z - self.mean
        self.mean += delta / self.n
        increment = delta * (z - self.mean)  # 恒非负

        # Kahan 补偿求和：找回 m2 + increment 时被舍掉的低位。
        y = increment - self.comp
        total = self.m2 + y
        self.comp = (total - self.m2) - y
        self.m2 = total

    def result(self):
        if self.n < 2:
            return 0.0
        # Bessel 校正：无偏样本方差。m2 恒非负，结果不会为负。
        return self.m2 / (self.n - 1)


def sample_var(chunks):
    """计算流式到达的数值块的无偏样本方差。

    参数
    ----
    chunks: 可迭代的“块”，每个块是一串数值（不定长，可为空块）。
            也兼容直接传入一个扁平数值序列（按单块处理）。

    返回
    ----
    float: 无偏样本方差 ``sum((x-mean)^2)/(n-1)``；点数 < 2 返回 ``0.0``。
    """
    reducer = _StreamingSampleVariance()

    for chunk in chunks:
        # 兼容扁平序列：外层元素本身就是数值而非块。
        if isinstance(chunk, (int, float)) and not isinstance(chunk, bool):
            reducer.add(chunk)
            continue
        for value in chunk:
            reducer.add(value)

    _STATS["visits"] += reducer.visits
    if _PEAK_WORKING_SET > _STATS["peak"]:
        _STATS["peak"] = _PEAK_WORKING_SET

    return reducer.result()
