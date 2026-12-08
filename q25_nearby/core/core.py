"""最近邻查询：构建可复用的 kd-tree 索引，查询时按切分平面剪枝。

结构
----
叶子节点  (0, ids)                 ids 为落在该叶子的点下标
内部节点  (1, axis, split, left, right)

内部节点只保存一个切分轴和一个切分值；点坐标本身仍由调用方持有，
索引只引用其下标。因此索引常驻的数值个数是：
    叶子里的下标总数 n + 每个内部节点的 axis/split 两个数值。

查询在切分平面上的距离是到另一侧子树的距离下界：仅当该下界不大于
当前第 k 近邻距离时才进入另一侧，所以结果与逐对比较完全一致（并列
距离处允许返回任意一个同距点）。
"""

import heapq

_STATS = {"index": 0, "cands": 0}

_LEAF = 16


def reset_stats():
    _STATS["index"] = 0
    _STATS["cands"] = 0


def stats():
    return dict(_STATS)


def _build(ids, points, dims, depth, leaf, counter):
    """返回 (node, 内部节点数)。"""
    n = len(ids)
    if n <= leaf:
        counter[0] += n
        return (0, tuple(ids)), 0
    axis = depth % dims if dims else 0
    ids.sort(key=lambda i: points[i][axis])
    mid = n // 2
    split = points[ids[mid]][axis]
    left, li = _build(ids[:mid], points, dims, depth + 1, leaf, counter)
    right, ri = _build(ids[mid:], points, dims, depth + 1, leaf, counter)
    counter[0] += 2  # axis + split
    return (1, axis, split, left, right), li + ri + 1


class _Handle(object):
    __slots__ = ("points", "dims", "tree", "n")

    def __init__(self, points, dims, tree, n):
        self.points = points
        self.dims = dims
        self.tree = tree
        self.n = n


def prepare(points):
    """把点集变成可复用的查询句柄（建索引的时间不与查询混算）。"""
    pts = list(points)
    n = len(pts)
    dims = len(pts[0]) if n else 0
    if n:
        counter = [0]
        tree, _ = _build(list(range(n)), pts, dims, 0, _LEAF, counter)
        _STATS["index"] = counter[0]
    else:
        tree = None
        _STATS["index"] = 0
    return _Handle(pts, dims, tree, n)


def _dist2(p, q, dims):
    s = 0.0
    for j in range(dims):
        d = p[j] - q[j]
        s += d * d
    return s


def _knn(tree, pts, q, dims, k):
    """返回按距离升序（同距按下标升序）的 k 个 (dist2, index)。"""
    cands = _STATS
    best = []                 # (-dist2, -index, index, dist2)，根为最差
    push = heapq.heappush
    replace = heapq.heapreplace

    def visit(node):
        if node[0] == 0:
            for i in node[1]:
                d = _dist2(pts[i], q, dims)
                cands["cands"] += 1
                if len(best) < k:
                    push(best, (-d, -i, i, d))
                elif d < -best[0][0] or (d == -best[0][0] and i < -best[0][1]):
                    replace(best, (-d, -i, i, d))
        else:
            axis = node[1]
            diff = q[axis] - node[2]
            first, second = (node[3], node[4]) if diff < 0 else (node[4], node[3])
            visit(first)
            # 另一侧最近可能距离是 diff^2；只有不大于当前第 k 距离才可能
            # 出现更近（或同距更小下标）的点。
            if len(best) < k or diff * diff <= -best[0][0]:
                visit(second)

    visit(tree)
    out = sorted((d, i) for _, _, i, d in best)
    return out


def search(handle, queries, k=1):
    """返回每条查询最近的 k 个点的下标（按距离升序）。"""
    k = int(k)
    result = []
    if not handle.n or k <= 0:
        return [[] for _ in queries]
    if k > handle.n:
        k = handle.n
    tree, pts, dims = handle.tree, handle.points, handle.dims
    for q in queries:
        result.append([i for _, i in _knn(tree, pts, q, dims, k)])
    return result
