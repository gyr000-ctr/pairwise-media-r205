
import time

import cases
import core


def measure():
    chunks = cases.sample("ragged")
    core.reset_stats()
    t0 = time.perf_counter()
    for _ in range(20):
        core.sample_var(chunks)
    dt = (time.perf_counter() - t0) / 20.0
    st = core.stats()
    v = core.sample_var(chunks)
    return {"n": sum(len(c) for c in chunks), "visits": st["visits"] // 20,
            "peak": st["peak"], "ms": dt * 1e3, "var": v}


def main():
    m = measure()
    print("var n=%d visits=%d peak=%d ms=%.4f value=%.6f"
          % (m["n"], m["visits"], m["peak"], m["ms"], m["var"]))
    return m


if __name__ == "__main__":
    main()
