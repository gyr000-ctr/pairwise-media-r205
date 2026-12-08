
"""输入生成（运行时随机 + 隐藏参数）。"""
import random


def cloud(case="uniform", seed=23, n=4000, q=20, dim=3):
    rnd = random.Random(seed)
    if case == "uniform":
        pts = [tuple(rnd.uniform(0.0, 100.0) for _ in range(dim)) for _ in range(n)]
        qs = [tuple(rnd.uniform(0.0, 100.0) for _ in range(dim)) for _ in range(q)]
    elif case == "clustered":
        ncl = max(4, n // 100)
        centers = [tuple(rnd.uniform(10.0, 90.0) for _ in range(dim)) for _ in range(ncl)]
        pts = []
        for _ in range(n):
            c = centers[rnd.randrange(ncl)]
            pts.append(tuple(c[i] + rnd.gauss(0.0, 1.5) for i in range(dim)))
        qs = []
        for _ in range(q):
            c = centers[rnd.randrange(ncl)]
            qs.append(tuple(c[i] + rnd.gauss(0.0, 2.0) for i in range(dim)))
    elif case == "line":
        pts = [(rnd.uniform(0.0, 100.0), 50.0, 50.0) for _ in range(n)]
        qs = [(rnd.uniform(0.0, 100.0), 50.0 + rnd.uniform(-30.0, 30.0),
               50.0 + rnd.uniform(-30.0, 30.0)) for _ in range(q)]
    elif case == "dupes":
        pool = [tuple(rnd.uniform(0.0, 100.0) for _ in range(dim)) for _ in range(50)]
        pts = [pool[rnd.randrange(len(pool))] for _ in range(n)]
        qs = [tuple(rnd.uniform(0.0, 100.0) for _ in range(dim)) for _ in range(q)]
    else:
        raise ValueError(case)
    return pts, qs


def small(seed=31, n=120, q=5, dim=2):
    rnd = random.Random(seed)
    pts = [tuple(rnd.uniform(-1.0, 1.0) for _ in range(dim)) for _ in range(n)]
    qs = [tuple(rnd.uniform(-1.0, 1.0) for _ in range(dim)) for _ in range(q)]
    return pts, qs
