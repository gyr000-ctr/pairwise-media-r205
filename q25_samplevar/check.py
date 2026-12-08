
"""公开检查：只断性质与预算，不含实现。"""
import sys

import cases
import core


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def near(got, want, tol=1e-9):
    return abs(got - want) <= tol * max(1.0, abs(want))


def main():
    # 性质 1：已知精确值（无偏估计才等于 32/7，除以 n 会得到 4）
    got = core.sample_var(cases.sample("classic"))
    if not near(got, 32.0 / 7.0, 1e-12):
        fail("经典样本上 %.17g 不等于 32/7" % got)

    # 性质 2：隐藏构造——四个点的精确值
    got = core.sample_var([[1.0, 2.0], [3.0, 4.0]])
    if not near(got, 5.0 / 3.0, 1e-12):
        fail("隐藏构造上 %.17g 不等于 5/3" % got)

    # 性质 3：平移不变（大坐标不许把结果带偏或带负）
    plain = cases.sample("plain")
    v0 = core.sample_var(plain)
    v1 = core.sample_var(cases.shift(plain, 1e6))
    if not near(v1, v0, 1e-9):
        fail("平移 1e6 后方差 %.17g 偏离 %.17g" % (v1, v0))
    if v0 <= 0.0:
        fail("正常数据的方差必须为正")

    # 性质 4：尺度不变——放大 1000 倍，方差放大 10^6 倍
    v2 = core.sample_var(cases.scale(plain, 1000.0))
    if not near(v2, v0 * 1e6, 1e-9):
        fail("放大 1000 倍后方差 %.17g 不等于 %.17g" % (v2, v0 * 1e6))

    # 性质 5：换分块方式结果不变
    a = core.sample_var(cases.sample("ragged"))
    b = core.sample_var(cases.resplit(cases.sample("ragged"), 11))
    if abs(a - b) > 1e-12 * max(1.0, abs(a)):
        fail("换分块后 %.17g -> %.17g" % (a, b))

    # 性质 6：退化输入
    if abs(core.sample_var(cases.sample("const"))) > 1e-12:
        fail("常量样本方差应为 0")
    if core.sample_var([[5.0]]) != 0.0 or core.sample_var([]) != 0.0:
        fail("点数不足 2 时应给出 0")

    # 性质 7：内存与访问预算——常数工作集，不许把整条流存下来
    chunks = cases.sample("plain")
    core.reset_stats()
    core.sample_var(chunks)
    st = core.stats()
    n = sum(len(c) for c in chunks)
    if st["visits"] > n * 1.05:
        fail("访问次数 %d 超过点数的 1.05 倍" % st["visits"])
    if st["peak"] > 64:
        fail("峰值工作集 %d 超过 64 个数值" % st["peak"])
    if st["peak"] > max(len(c) for c in chunks):
        fail("峰值工作集 %d 超过最大块 %d" % (st["peak"], max(len(c) for c in chunks)))

    import bench
    bench.main()
    print("OK samplevar")
    sys.exit(0)


if __name__ == "__main__":
    main()
