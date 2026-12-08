
"""公开检查：只断性质与预算，不含实现。"""
import sys

import cases
import core


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def dist2(p, q):
    s = 0.0
    for i in range(len(q)):
        d = p[i] - q[i]
        s += d * d
    return s


def truth(pts, q, k):
    ds = sorted(dist2(p, q) for p in pts)
    return ds[:k]


def main():
    # 性质 1：与逐对比较的结果一致（含重复点与退化分布）
    for case in ("uniform", "clustered", "line", "dupes"):
        pts, qs = cases.cloud(case, n=600, q=8)
        handle = core.prepare(pts)
        got = core.search(handle, qs, 3)
        if len(got) != len(qs) or any(len(g) != 3 for g in got):
            fail("case=%s 返回的结构不对" % case)
        for qi, q in enumerate(qs):
            want = truth(pts, q, 3)
            gotd = [dist2(pts[i], q) for i in got[qi]]
            for a, b in zip(gotd, want):
                if abs(a - b) > 1e-9 * max(1.0, abs(b)):
                    fail("case=%s 查询 %d 的第 k 近邻距离 %.17g 不等于 %.17g"
                         % (case, qi, a, b))

    # 性质 2：隐藏构造——二维格点上的手算答案
    spots = [(0.0, 0.0), (10.0, 0.0), (0.0, 10.0), (10.0, 10.0)]
    h = core.prepare(spots)
    res = core.search(h, [(0.4, 0.3), (9.1, 9.4), (5.0, 5.0)], 1)
    if res[0] != [0] or res[1] != [3]:
        fail("隐藏格点构造的最邻近邻不对：%r" % (res,))
    if len(res[2]) != 1:
        fail("隐藏格点构造返回结构不对")

    # 性质 3：同一句柄可反复使用，结果稳定
    pts, qs = cases.small()
    handle = core.prepare(pts)
    a = core.search(handle, qs, 2)
    b = core.search(handle, qs, 2)
    if a != b:
        fail("同一句柄两次查询结果不同")
    if core.search(core.prepare([]), qs[:1], 1) != [[]]:
        fail("空索引应返回空结果")

    # 性质 4：加速比与索引内存两条阈值同时达标
    import bench
    m = bench.measure("uniform")
    if m["speedup"] < 8.0:
        fail("加速比 %.1fx 低于 8x" % m["speedup"])
    if m["index"] > 3 * m["n"] * m["dim"]:
        fail("索引常驻 %d 个数值超过点数乘维度的 3 倍（上限 %d）"
             % (m["index"], 3 * m["n"] * m["dim"]))
    print("speedup=%.1fx index=%d (limit %d)"
          % (m["speedup"], m["index"], 3 * m["n"] * m["dim"]))

    import bench as _b
    _b.main()
    print("OK nearby")
    sys.exit(0)


if __name__ == "__main__":
    main()
