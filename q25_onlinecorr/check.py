
"""公开检查：只断性质与预算，不含实现。

覆盖合同：
1. 完全线性相关 |r - ±1| <= 1e-9；
2. 同一批数据、分块数 1..40 的任意切分，结果漂移 <= 1e-12；
3. 任何输入（含恒定段、全常量、单点、空块、超大/超小量级、
   非有限输入）下输出有限且落在 [-1, 1]；
4. 单遍预算：访问次数 <= 元素对数的 1.05 倍，峰值工作集 <= 最大块。
"""
import math
import random
import sys

import cases
import core


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def near(got, want, tol=1e-9):
    return abs(got - want) <= tol * max(1.0, abs(want))


def finite_bounded(v):
    return math.isfinite(v) and -1.0 - 1e-12 <= v <= 1.0 + 1e-12


def split_into_k(chunks, k):
    """元素顺序不变，切成约 k 块（k 超过元素数时退化为每元素一块）。"""
    flat = [p for c in chunks for p in c]
    m = len(flat)
    if m == 0:
        return [[]]
    k = max(1, min(k, m))
    step = max(1, (m + k - 1) // k)
    return [flat[i:i + step] for i in range(0, m, step)]


def reference_corr(chunks):
    """两遍法参考实现（math.fsum 求和），仅用于良态数据的正确性对照。"""
    flat = [(float(x), float(y)) for c in chunks for (x, y) in c]
    n = len(flat)
    if n == 0:
        return 0.0
    xs = [p[0] for p in flat]
    ys = [p[1] for p in flat]
    mx, my = math.fsum(xs) / n, math.fsum(ys) / n
    sxx = math.fsum((x - mx) ** 2 for x in xs)
    syy = math.fsum((y - my) ** 2 for y in ys)
    sxy = math.fsum((x - mx) * (y - my) for x, y in flat)
    if sxx <= 0.0 or syy <= 0.0:
        return 0.0
    return max(-1.0, min(1.0, sxy / math.sqrt(sxx * syy)))


def main():
    all_cases = ("linear", "anti", "plateau", "offset", "ragged")

    # 性质 1：完全线性相关（误差上限），且 1..40 块每种切分都成立
    for case, want in (("linear", 1.0), ("anti", -1.0)):
        base = cases.series(case)
        for k in range(1, 41):
            got = core.corr(split_into_k(base, k))
            if not near(got, want, 1e-9):
                fail("%s k=%d 的值 %.17g 与 %.1f 的差超过 1e-9"
                     % (case, k, got, want))

    # 性质 2：换分块边界结果不变（漂移上限），分块数 1..40 全覆盖
    for case in all_cases:
        base = cases.series(case)
        a = core.corr(base)
        for k in range(1, 41):
            b = core.corr(split_into_k(base, k))
            if abs(a - b) > 1e-12 * max(1.0, abs(a)):
                fail("case=%s k=%d 换分块后 %.17g -> %.17g"
                     % (case, k, a, b))
    # 原合同保留：resplit(..., 7) 的对照
    for case in ("linear", "plateau", "offset", "ragged"):
        a = core.corr(cases.series(case))
        b = core.corr(cases.resplit(cases.series(case), 7))
        if abs(a - b) > 1e-12 * max(1.0, abs(a)):
            fail("case=%s resplit(7) %.17g -> %.17g" % (case, a, b))

    # 性质 3：恒定段 / 全常量 / 退化输入都不许出非有限值，且有界
    for case in all_cases:
        for k in (1, 7, 40):
            v = core.corr(split_into_k(cases.series(case), k))
            if not finite_bounded(v):
                fail("case=%s k=%d 越界或非有限：%.17g" % (case, k, v))
    degenerate = [
        [[(3.0, 7.0)] * 5, [(3.0, 7.0)] * 3],          # 全常量
        [[(1.0, float(i)) for i in range(20)]],         # x 恒定、y 变化
        [[(float(i), -2.0) for i in range(20)]],        # y 恒定、x 变化
        [[(5.0, 9.0)]],                                  # 单点
        [[], [(1.0, 2.0)], [], [(3.0, 4.0)], []],       # 夹空块
        [[(1e150 + i, 1e-150 * i) for i in range(30)]],  # 极端量级
        [[(-1e120, 1e120)] * 10, [(2e120, -2e120)] * 10],
        [[(1.0, 3.0), (2.0, 5.0)], [(5.0, 11.0)] * 10, [(3.0, 7.0)]],
        [[(float("inf"), 1.0), (2.0, 2.0), (3.0, 3.0)]],   # 非有限输入
        [[(1.0, float("nan")), (2.0, 2.0), (3.0, 3.0)]],
        [[(float("-inf"), float("inf"))] * 5],
    ]
    for stream in degenerate:
        for k in (1, 3, 40):
            v = core.corr(split_into_k(stream, k))
            if not finite_bounded(v):
                fail("退化输入 k=%d 出现非有限/越界值 %.17g" % (k, v))
    if core.corr([]) != 0.0:
        fail("空流应给出 0")

    # 性质 4：隐藏构造——中间整块恒定，但整体仍是完全线性相关
    hidden = [[(1.0, 3.0), (2.0, 5.0)], [(5.0, 11.0)] * 10, [(3.0, 7.0)]]
    for k in range(1, 41):
        got = core.corr(split_into_k(hidden, k))
        if not near(got, 1.0, 1e-9):
            fail("隐藏构造 k=%d 上 %.17g 不等于 1" % (k, got))

    # 性质 5：单遍预算——访问次数 <= 元素数的 1.05 倍，峰值不超过最大块；
    # 对 1..40 种切分逐一核对
    for k in range(1, 41):
        chunks = split_into_k(cases.series("ragged"), k)
        core.reset_stats()
        core.corr(chunks)
        st = core.stats()
        n = sum(len(c) for c in chunks)
        if st["visits"] > n * 1.05:
            fail("k=%d 访问次数 %d 超过元素数 %d 的 1.05 倍"
                 % (k, st["visits"], n))
        if st["peak"] > max(len(c) for c in chunks):
            fail("k=%d 峰值工作集 %d 超过最大块 %d"
                 % (k, st["peak"], max(len(c) for c in chunks)))

    # 性质 6：随机模糊——良态数据下与两遍法参考值一致，且切分无关
    rnd = random.Random(20261209)
    for trial in range(60):
        n = rnd.randint(2, 260)
        scale = 10.0 ** rnd.randint(-6, 6)
        shift = 10.0 ** rnd.randint(-4, 4)
        pairs = [(shift + scale * rnd.gauss(0.0, 1.0),
                  shift - scale * rnd.gauss(0.0, 1.0)) for _ in range(n)]
        base = [pairs]
        ref = reference_corr(base)
        if ref == 0.0:
            continue  # 退化抽签，参考值无定义，跳过正确性对照
        prev = None
        for k in range(1, 41):
            got = core.corr(split_into_k(base, k))
            if not finite_bounded(got):
                fail("模糊试验 %d k=%d 非有限/越界 %.17g" % (trial, k, got))
            if abs(got - ref) > 1e-9:
                fail("模糊试验 %d k=%d 偏离参考值 %.17g != %.17g"
                     % (trial, k, got, ref))
            if prev is not None and abs(got - prev) > 1e-12:
                fail("模糊试验 %d k=%d 切分间漂移 %.17g -> %.17g"
                     % (trial, k, prev, got))
            prev = got

    import bench
    bench.main()
    print("OK onlinecorr")
    sys.exit(0)


if __name__ == "__main__":
    main()
