
"""输入生成（运行时随机 + 隐藏参数）。"""
import random


def _tokens(rnd, n):
    out = []
    for _ in range(n):
        d = rnd.randrange(3)
        if d == 0:
            out.append(str(rnd.randint(-99999, 99999)))
        elif d == 1:
            out.append("%s%d.%03d" % ("-" if rnd.random() < 0.5 else "",
                                      rnd.randint(0, 9999), rnd.randint(0, 999)))
        else:
            out.append("%s0.%04d" % ("-" if rnd.random() < 0.5 else "",
                                     rnd.randint(0, 9999)))
    return out


def num_stream(case="mixed", seed=17):
    """返回 (分块字节列表, 整条流的文本)。"""
    rnd = random.Random(seed)
    if case == "mixed":
        text = " ".join(_tokens(rnd, 300))
        sizes = [rnd.choice([1, 2, 5, 9, 17]) for _ in range(len(text))]
    elif case == "shatter":
        text = " ".join(_tokens(rnd, 160))
        sizes = [1] * len(text)
    elif case == "blocky":
        text = " ".join(_tokens(rnd, 400))
        sizes = [128] * len(text)
    elif case == "spiky":
        text = "\n".join(_tokens(rnd, 200))
        sizes = [rnd.choice([1, 1, 1, 64]) for _ in range(len(text))]
    else:
        raise ValueError(case)
    data = text.encode("ascii")
    chunks, i, k = [], 0, 0
    while i < len(data):
        m = sizes[k % len(sizes)]
        k += 1
        chunks.append(data[i:i + m])
        i += m
    return chunks, text
