
import time

import cases
import core


def measure():
    chunks, text = cases.num_stream("blocky")
    core.reset_stats()
    t0 = time.perf_counter()
    for _ in range(5):
        core.parse_numbers(chunks)
    dt = (time.perf_counter() - t0) / 5.0
    st = core.stats()
    vals = core.parse_numbers(chunks)
    return {"bytes": len(text), "count": len(vals), "visits": st["visits"] // 5,
            "peak": st["peak"], "ms": dt * 1e3}


def main():
    m = measure()
    print("parse bytes=%d count=%d visits=%d peak=%d ms=%.4f"
          % (m["bytes"], m["count"], m["visits"], m["peak"], m["ms"]))
    return m


if __name__ == "__main__":
    main()
