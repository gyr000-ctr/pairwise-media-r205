
import time

import cases
import core


def measure():
    chunks = cases.series("ragged")
    t0 = time.perf_counter()
    for _ in range(200):
        core.corr(chunks)
    dt = (time.perf_counter() - t0) / 200.0
    core.reset_stats()
    r = core.corr(chunks)
    st = core.stats()
    return {"n": sum(len(c) for c in chunks), "visits": st["visits"],
            "peak": st["peak"], "ms": dt * 1e3, "r": r}


def main():
    m = measure()
    print("corr n=%d visits=%d peak=%d ms=%.4f r=%.9f"
          % (m["n"], m["visits"], m["peak"], m["ms"], m["r"]))
    return m


if __name__ == "__main__":
    main()
