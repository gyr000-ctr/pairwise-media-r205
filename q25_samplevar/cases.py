
"""输入生成（运行时随机 + 隐藏参数）。"""
import random


def sample(case="ragged", seed=13):
    rnd = random.Random(seed)
    if case == "classic":
        flat = [2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]
    elif case == "plain":
        flat = [float(rnd.randint(0, 99)) for _ in range(4000)]
    elif case == "small":
        flat = [float(rnd.randint(0, 9)) for _ in range(6)]
    elif case == "const":
        flat = [-7.5] * 25
    elif case == "ragged":
        flat = [float(rnd.randint(0, 99)) for _ in range(1200)]
    else:
        raise ValueError(case)
    if case == "classic":
        return [flat[i:i + 3] for i in range(0, len(flat), 3)]
    step = {"plain": 43, "small": 4, "const": 6, "ragged": 7}[case]
    return [flat[i:i + step] for i in range(0, len(flat), step)]


def resplit(chunks, parts=11):
    flat = [v for c in chunks for v in c]
    step = max(1, (len(flat) + parts - 1) // parts)
    return [flat[i:i + step] for i in range(0, len(flat), step)]


def shift(chunks, base):
    return [[v + base for v in c] for c in chunks]


def scale(chunks, factor):
    return [[v * factor for v in c] for c in chunks]
