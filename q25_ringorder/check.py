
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
    # 性质 1：与精确求和的相对误差
    for case in ("mixed", "cancel", "wide", "pair", "five"):
        parts = cases.ring(case)
        res = core.allreduce(parts)
        if len(res) != len(parts):
            fail("case=%s 返回的节点数不对" % case)
        truth = [math.fsum(col) for col in zip(*parts)]
        for r, vec in enumerate(res):
            if len(vec) != len(truth):
                fail("case=%s 节点 %d 的向量长度不对" % (case, r))
            for i, t in enumerate(truth):
                if not math.isfinite(vec[i]):
                    fail("case=%s 出现非有限值" % case)
                if not near(vec[i], t, 1e-9):
                    fail("case=%s 第 %d 列的误差 %.17g -> %.17g 超过 1e-9"
                         % (case, i, t, vec[i]))

    # 性质 2：各节点结果一致；换起始节点也一致
    for case in ("mixed", "cancel"):
        parts = cases.ring(case)
        res = core.allreduce(parts)
        base = res[0]
        for vec in res[1:]:
            if vec != base:
                fail("case=%s 各节点结果不一致" % case)
        rot = core.allreduce(cases.rotate(parts, 3))
        for i, t in enumerate(base):
            if abs(rot[0][i] - t) > 1e-9 * max(1.0, abs(t)):
                fail("case=%s 换起始节点后第 %d 列从 %.17g 变成 %.17g"
                     % (case, i, t, rot[0][i]))

    # 性质 3：隐藏构造——极端的相消
    hidden = [[1e16, 1.0], [-1e16, 2.0]]
    res = core.allreduce(hidden)
    want = [0.0, 3.0]
    for r, vec in enumerate(res):
        for i, t in enumerate(want):
            if not near(vec[i], t, 1e-9):
                fail("隐藏构造节点 %d 第 %d 列 %.17g 不等于 %.17g"
                     % (r, i, vec[i], t))

    # 性质 4：单节点与空输入
    one = [[1.5, -2.5, 0.25]]
    if core.allreduce(one) != [one[0]]:
        fail("单节点应原样返回")
    if core.allreduce([]) != []:
        fail("空输入应返回空")

    # 性质 5：轮数与峰值预算
    for case in ("pair", "five", "mixed"):
        parts = cases.ring(case)
        core.reset_stats()
        core.allreduce(parts)
        st = core.stats()
        peers = len(parts)
        cap = 3 * (peers - 1)
        if st["rounds"] > cap:
            fail("case=%s 轮数 %d 超过上限 %d" % (case, st["rounds"], cap))
        if st["msgs"] > cap:
            fail("case=%s 消息数 %d 超过上限 %d" % (case, st["msgs"], cap))
        if st["peak"] > 2 * len(parts[0]):
            fail("case=%s 峰值工作集 %d 超过 2 倍向量长度"
                 % (case, st["peak"]))

    import bench
    bench.main()
    print("OK ringorder")
    sys.exit(0)


if __name__ == "__main__":
    main()
