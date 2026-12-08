
import time

import cases
import core


def _brute_all(pts, qs):
    out = []
    for q in qs:
        best = 0
        bd = None
        for i, p in enumerate(pts):
            d2 = 0.0
            for j in range(len(q)):
                d = p[j] - q[j]
                d2 += d * d
            if bd is None or d2 < bd:
                bd = d2
                best = i
        out.append(best)
    return out


def measure(case="uniform"):
    pts, qs = cases.cloud(case)
    core.reset_stats()
    t0 = time.perf_counter()
    handle = core.prepare(pts)
    build_ms = (time.perf_counter() - t0) * 1e3
    t0 = time.perf_counter()
    got = core.search(handle, qs, 1)
    fast_ms = (time.perf_counter() - t0) * 1e3
    t0 = time.perf_counter()
    _brute_all(pts, qs)
    base_ms = (time.perf_counter() - t0) * 1e3
    st = core.stats()
    speedup = base_ms / fast_ms if fast_ms > 0 else 0.0
    return {"case": case, "n": len(pts), "q": len(qs), "dim": len(pts[0]),
            "hits": len(got), "build_ms": build_ms, "base_ms": base_ms,
            "fast_ms": fast_ms, "speedup": speedup,
            "index": st["index"], "cands": st["cands"]}


def main():
    for case in ("uniform", "clustered"):
        m = measure(case)
        print("knn case=%s n=%d q=%d dim=%d build_ms=%.2f base_ms=%.2f "
              "fast_ms=%.2f speedup=%.1fx index=%d cands=%d"
              % (m["case"], m["n"], m["q"], m["dim"], m["build_ms"],
                 m["base_ms"], m["fast_ms"], m["speedup"], m["index"],
                 m["cands"]))
    return measure("uniform")


if __name__ == "__main__":
    main()
