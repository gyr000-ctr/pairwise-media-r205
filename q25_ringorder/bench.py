
import time

import cases
import core


def measure():
    parts = cases.ring("mixed")
    t0 = time.perf_counter()
    for _ in range(50):
        core.allreduce(parts)
    dt = (time.perf_counter() - t0) / 50.0
    core.reset_stats()
    res = core.allreduce(parts)
    st = core.stats()
    return {"peers": len(parts), "dim": len(parts[0]), "rounds": st["rounds"],
            "msgs": st["msgs"], "peak": st["peak"], "ms": dt * 1e3,
            "head": res[0][0]}


def main():
    m = measure()
    print("ring peers=%d dim=%d rounds=%d msgs=%d peak=%d ms=%.4f head=%.6f"
          % (m["peers"], m["dim"], m["rounds"], m["msgs"], m["peak"],
             m["ms"], m["head"]))
    return m


if __name__ == "__main__":
    main()
