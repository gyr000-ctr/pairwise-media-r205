
"""验收检查：功能正确性 + 数值精度 + 代数性质 + 流式预算。

运行：cd q25_samplevar && python check.py

前 7 条是任务自带的公开检查（经典精确值、隐藏构造、平移/尺度、换块、
退化输入、访问与工作集预算、bench 指标）；第 8 条起是按题目要求加固的
独立核对：用 fractions.Fraction 对输入浮点的精确有理值作真值，覆盖
“百万坐标 + 极小散布”的对抗情形，并严格核对平移/缩放的代数性质与
任意分块的逐位一致性、标准库-only 约束。
"""
import ast
import math
import os
import pathlib
import random
import sys
from fractions import Fraction

# 无论从哪个工作目录启动、是否使用 `python -I` 隔离模式，
# 都保证能导入脚本同目录下的 cases.py 与 core 包。
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cases
import core


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def near(got, want, tol=1e-9):
    return abs(got - want) <= tol * max(1.0, abs(want))


def rel_err(got, want):
    """相对误差；真值为 0 时退化为绝对误差。"""
    if want == 0.0:
        return abs(got)
    return abs(got - want) / abs(want)


def exact_sample_var(values):
    """独立真值：把每个输入浮点当作其精确有理值，计算无偏样本方差。"""
    n = len(values)
    if n < 2:
        return 0.0
    xs = [Fraction(v) for v in values]
    mean = sum(xs, Fraction(0)) / n
    ss = sum((x - mean) * (x - mean) for x in xs)
    return float(ss / (n - 1))


def chunks_of(flat, size):
    return [flat[i:i + size] for i in range(0, len(flat), size)]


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

    # 性质 8：与 Fraction 精确真值的相对误差 <= 1e-9。
    # 刻意构造“坐标在百万/万亿附近、散布极小”的对抗流——朴素矩公式与
    # 裸 Welford（均值在大坐标网格上被量化）都会在这里显著失真。
    rnd = random.Random(20261209)
    oracle_cases = [
        ("百万整数", [1_000_000.0 + rnd.randint(0, 99) for _ in range(2000)]),
        ("百万+1e-6高斯", [1_000_000.0 + rnd.gauss(0.0, 1e-6) for _ in range(800)]),
        ("百万两点差1e-9", [1_000_000.0, 1_000_000.0 + 1e-9]),
        ("百万+1e-9高斯", [1_000_000.0 + rnd.gauss(0.0, 1e-9) for _ in range(64)]),
        ("万亿+1e-3高斯", [1e12 + rnd.gauss(0.0, 1e-3) for _ in range(500)]),
        ("普通分数高斯", [rnd.gauss(0.0, 3.0) for _ in range(1500)]),
        ("负百万整数", [-1_000_000.0 + rnd.randint(0, 99) for _ in range(1200)]),
    ]
    worst = 0.0
    for name, flat in oracle_cases:
        want = exact_sample_var(flat)
        got = core.sample_var(chunks_of(flat, 17))
        e = rel_err(got, want)
        worst = max(worst, e)
        if e > 1e-9:
            fail("精确真值对照[%s] 相对误差 %.3e > 1e-9（got=%.17g want=%.17g）"
                 % (name, e, got, want))
        if not math.isfinite(got) or got < 0.0:
            fail("精确真值对照[%s] 结果非有限或为负: %.17g" % (name, got))
    print("  精确真值对照 %d 组，最大相对误差 %.3e" % (len(oracle_cases), worst))

    # 性质 9：代数性质的严格核对。验收数据是小整数，整体平移 1e6 与
    # 整体乘 1000 都不产生浮点舍入，故要求位级成立（“不改变”/“正好”）。
    base_flat = [v for c in plain for v in c]
    v_base = core.sample_var([base_flat])
    v_shifted = core.sample_var(cases.shift(plain, 1e6))
    if v_shifted != v_base:
        fail("整体平移 1e6 后结果未位级不变: %.17g != %.17g" % (v_shifted, v_base))
    v_scaled = core.sample_var(cases.scale(plain, 1000.0))
    if v_scaled != v_base * 1_000_000.0:
        fail("整体放大 1000 倍未正好放大 1000000 倍: %.17g vs %.17g"
             % (v_scaled, v_base * 1_000_000.0))
    # 乘 2 的幂对任意浮点都是精确的，二次缩放律必须位级成立。
    rnd2 = random.Random(11)
    any_flat = [rnd2.gauss(0.0, 2.0) for _ in range(500)]
    v_any = core.sample_var([any_flat])
    v_2048 = core.sample_var([[x * 2048.0 for x in any_flat]])
    if v_2048 != v_any * (2048.0 * 2048.0):
        fail("放大 2048 倍后未位级放大 %g 倍: %.17g vs %.17g"
             % (2048.0 * 2048.0, v_2048, v_any * 2048.0 * 2048.0))

    # 性质 10：分块边界无关——在最难的对抗流上，逐点块/极小块/大块/
    # 单块的结果必须与单遍扁平序列逐位相同（归约只依赖元素顺序）。
    hard = [1_000_000.0 + rnd.gauss(0.0, 1e-6) for _ in range(1200)]
    ref = core.sample_var([hard])
    for cut in (1, 2, 3, 7, 37, 100000):
        got = core.sample_var(chunks_of(hard, cut))
        if got != ref:
            fail("对抗流按 %d 分块后结果非逐位一致: %.17g != %.17g" % (cut, got, ref))

    # 性质 11：极端分块预算——每块只有一个数时，访问次数恰为点数，
    # 峰值工作集仍是与规模无关的常数且 <= 64。
    big = [float((i * 37) % 1000) for i in range(20000)]
    core.reset_stats()
    v_big = core.sample_var([[v] for v in big])
    st2 = core.stats()
    if st2["visits"] != len(big):
        fail("单元素块流访问次数 %d != 点数 %d" % (st2["visits"], len(big)))
    if st2["peak"] > 64:
        fail("单元素块流峰值工作集 %d > 64" % st2["peak"])
    if rel_err(v_big, exact_sample_var(big)) > 1e-9:
        fail("2 万点单元素块流精度不足: rel=%.3e" % rel_err(v_big, exact_sample_var(big)))

    # 性质 12：只允许 Python 标准库——静态扫描 core 包的全部 import。
    stdlib = getattr(sys, "stdlib_module_names", set())
    core_dir = pathlib.Path(core.__file__).parent
    for py_file in sorted(core_dir.glob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                names = [node.module]
            else:
                continue
            for name in names:
                top = name.split(".")[0]
                if stdlib and top not in stdlib and top != "core":
                    fail("core/%s 引入了非标准库模块: %s" % (py_file.name, name))

    import bench
    bench.main()
    print("OK samplevar")
    sys.exit(0)


if __name__ == "__main__":
    main()
