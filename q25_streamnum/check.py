
"""公开检查：只断性质与预算，不含实现。"""
import sys

import cases
import core


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def main():
    # 性质 1：任意切分的结果与整条流一致（逐位相等）
    for case in ("mixed", "shatter", "blocky", "spiky"):
        chunks, text = cases.num_stream(case)
        want = [float(t) for t in text.split()]
        got = core.parse_numbers(chunks)
        if len(got) != len(want):
            fail("case=%s 解析出 %d 个数，应为 %d" % (case, len(got), len(want)))
        for i, (a, b) in enumerate(zip(got, want)):
            if a != b:
                fail("case=%s 第 %d 个数 %.17g 不等于 %.17g" % (case, i, a, b))

    # 性质 2：隐藏构造——逐字节切开的极短流
    hidden = [bytes([c]) for c in b"-0.5 3 -12.25 7.125"]
    got = core.parse_numbers(hidden)
    want = [-0.5, 3.0, -12.25, 7.125]
    if got != want:
        fail("隐藏构造得到 %r" % (got,))

    # 性质 3：换切分方式结果不变
    chunks, text = cases.num_stream("mixed")
    data = text.encode("ascii")
    for cut in (3, 29, 271):
        alt = [data[i:i + cut] for i in range(0, len(data), cut)]
        if core.parse_numbers(alt) != core.parse_numbers(chunks):
            fail("切成 %d 字节一块后结果改变" % cut)

    # 性质 4：空流与纯分隔符
    if core.parse_numbers([]) != [] or core.parse_numbers([b"  \n "]) != []:
        fail("没有数字时应返回空列表")

    # 性质 5：每字节消费次数与暂存峰值预算
    chunks, text = cases.num_stream("mixed")
    core.reset_stats()
    core.parse_numbers(chunks)
    st = core.stats()
    n = len(text)
    if st["visits"] > n * 1.02:
        fail("字节消费次数 %d 超过字节数 %d 的 1.02 倍" % (st["visits"], n))
    if st["peak"] > 32:
        fail("未完成数字的暂存峰值 %d 超过 32 字节" % st["peak"])

    import bench
    bench.main()
    print("OK streamnum")
    sys.exit(0)


if __name__ == "__main__":
    main()
