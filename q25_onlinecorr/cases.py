
"""输入生成（运行时随机 + 隐藏参数）。"""
import random


def series(case="ragged", seed=7):
    """返回分块列表，每块是一些 (x, y) 数值对。"""
    rnd = random.Random(seed)
    if case == "linear":
        xs = [rnd.uniform(-50.0, 50.0) for _ in range(240)]
        pairs = [(x, 3.0 * x + 7.0) for x in xs]
    elif case == "anti":
        xs = [rnd.uniform(-8.0, 8.0) for _ in range(180)]
        pairs = [(x, -2.0 * x) for x in xs]
    elif case == "plateau":
        xs = [rnd.uniform(-4.0, 4.0) for _ in range(60)]
        pairs = [(x, 0.5 * x - 1.0) for x in xs]
        pairs += [(2.5, -1.0)] * 40
        pairs += [(x, 0.5 * x - 1.0) for x in xs]
    elif case == "offset":
        pairs = [(1e6 + rnd.uniform(-1e-3, 1e-3),
                  2e6 + 3.0 * rnd.uniform(-1e-3, 1e-3)) for _ in range(300)]
    elif case == "ragged":
        pairs = [(rnd.gauss(0.0, 1.0), rnd.gauss(0.0, 2.0)) for _ in range(220)]
    else:
        raise ValueError(case)
    if case == "ragged":
        chunks, i = [], 0
        while i < len(pairs):
            m = rnd.choice([1, 2, 3, 7, 19, 41])
            chunks.append(pairs[i:i + m])
            i += m
        return chunks
    step = {"linear": 17, "anti": 11, "plateau": 13, "offset": 23}[case]
    return [pairs[i:i + step] for i in range(0, len(pairs), step)]


def resplit(chunks, parts=5):
    """同一批数据换一种到达的切分方式（元素顺序不变）。"""
    flat = [p for c in chunks for p in c]
    m = len(flat)
    step = max(1, (m + parts - 1) // parts)
    return [flat[i:i + step] for i in range(0, m, step)]
