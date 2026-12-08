
"""公开检查：只断性质与预算，不含实现。"""
import math
import sys

import cases
import core


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def near(got, want, tol=1e-9):
    return abs(got - want) <= tol * max(1.0, abs(want))


def main():
    # 性质 1：完全线性相关（误差上限）
    for case, want in (("linear", 1.0), ("anti", -1.0)):
        got = core.corr(cases.series(case))
        if not near(got, want, 1e-9):
            fail("%s 的值 %.17g 与 %.1f 的差超过 1e-9" % (case, got, want))

    # 性质 2：换分块边界结果不变（漂移上限）
    for case in ("linear", "plateau", "offset", "ragged"):
        a = core.corr(cases.series(case))
        b = core.corr(cases.resplit(cases.series(case), 7))
        if abs(a - b) > 1e-12 * max(1.0, abs(a)):
            fail("case=%s 换分块后 %.17g -> %.17g" % (case, a, b))

    # 性质 3：恒定段 / 全常量都不许出非有限值，且有界
    for case in ("plateau", "offset", "ragged", "linear"):
        v = core.corr(cases.series(case))
        if not math.isfinite(v):
            fail("case=%s 出现非有限值" % case)
        if v < -1.0 - 1e-12 or v > 1.0 + 1e-12:
            fail("case=%s 越界：%.17g" % (case, v))
    const = [[(3.0, 7.0)] * 5, [(3.0, 7.0)] * 3]
    v = core.corr(const)
    if not math.isfinite(v) or abs(v) > 1.0 + 1e-12:
        fail("常量序列上没有给出有限的相关系数")
    if core.corr([]) != 0.0:
        fail("空流应给出 0")

    # 性质 4：隐藏构造——中间整块恒定，但整体仍是完全线性相关
    hidden = [[(1.0, 3.0), (2.0, 5.0)], [(5.0, 11.0)] * 10, [(3.0, 7.0)]]
    got = core.corr(hidden)
    if not near(got, 1.0, 1e-9):
        fail("隐藏构造上 %.17g 不等于 1" % got)

    # 性质 5：单遍预算——访问次数 <= 元素数的 1.05 倍，峰值不超过最大块
    chunks = cases.series("ragged")
    core.reset_stats()
    core.corr(chunks)
    st = core.stats()
    n = sum(len(c) for c in chunks)
    if st["visits"] > n * 1.05:
        fail("访问次数 %d 超过元素数 %d 的 1.05 倍" % (st["visits"], n))
    if st["peak"] > max(len(c) for c in chunks):
        fail("峰值工作集 %d 超过最大块 %d" % (st["peak"], max(len(c) for c in chunks)))

    import bench
    bench.main()
    print("OK onlinecorr")
    sys.exit(0)


if __name__ == "__main__":
    main()
