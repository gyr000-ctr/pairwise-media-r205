
"""输入生成（运行时随机 + 隐藏参数）。"""
import random


def ring(case="mixed", seed=5):
    """返回每个节点持有的局部向量。"""
    rnd = random.Random(seed)
    if case == "mixed":
        return [[rnd.uniform(-1e6, 1e6) for _ in range(48)] for _ in range(8)]
    if case == "cancel":
        parts = []
        for r in range(8):
            vec = [0.0] * 8
            vec[r] = 1e16
            vec[(r + 3) % 8] = -1e16
            vec[(r + 5) % 8] = (r + 1) * 0.5
            parts.append(vec)
        return parts
    if case == "wide":
        return [[rnd.uniform(-1.0, 1.0) * (10.0 ** rnd.randint(-6, 6))
                 for _ in range(24)] for _ in range(8)]
    if case == "pair":
        return [[rnd.uniform(-1e9, 1e9) for _ in range(12)] for _ in range(2)]
    if case == "five":
        return [[rnd.uniform(-1e9, 1e9) for _ in range(12)] for _ in range(5)]
    raise ValueError(case)


def rotate(parts, by=3):
    return [list(v) for v in (parts[by:] + parts[:by])]
