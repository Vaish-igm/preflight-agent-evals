"""Profile the verifier pipeline: latency per run, throughput, memory, bottlenecks.

Usage:  python benchmarks/profile_preflight.py [--config configs/default.json] [--repeat 3]
Writes runs/profile_<timestamp>.json and prints a summary. Numbers depend on your machine.
"""
import argparse
import cProfile
import io
import json
import pstats
import statistics
import sys
import time
import tracemalloc
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from preflight.audit import run_audit          # noqa: E402
from preflight.config import load_config       # noqa: E402
from preflight.tasks import SAMPLE_TASKS       # noqa: E402


def _child_peak_rss_mb():
    try:
        import resource
        peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        return round(peak / 1024 / (1024 if sys.platform == "darwin" else 1), 1)
    except (ImportError, AttributeError):        # not available on Windows
        return None


def _measure(cfg, repeat):
    walls, durations = [], []
    for _ in range(repeat):
        audit = run_audit(SAMPLE_TASKS, cfg)
        walls.append(audit["wall_s"])
        durations += audit["durations"]
    runs_per_audit = len(audit["durations"])
    wall = statistics.median(walls)
    q = statistics.quantiles(durations, n=20)
    return {"concurrency": cfg.concurrency, "repeat": repeat, "runs_per_audit": runs_per_audit,
            "median_wall_s": round(wall, 3), "runs_per_hour": round(runs_per_audit / wall * 3600),
            "tasks_per_hour": round(len(SAMPLE_TASKS) / wall * 3600),
            "latency_p50_s": round(statistics.median(durations), 3), "latency_p95_s": round(q[18], 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=None)
    ap.add_argument("--repeat", type=int, default=3)
    args = ap.parse_args()
    cfg = load_config(args.config)

    tracemalloc.start()
    sequential = _measure(replace(cfg, concurrency=1), args.repeat)
    parallel = _measure(cfg, args.repeat)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    prof = cProfile.Profile()
    prof.enable()
    run_audit(SAMPLE_TASKS, replace(cfg, concurrency=1))
    prof.disable()
    buf = io.StringIO()
    pstats.Stats(prof, stream=buf).sort_stats("cumulative").print_stats(12)

    report = {"machine_note": "numbers are specific to this machine",
              "sequential": sequential, "parallel": parallel,
              "speedup": round(sequential["median_wall_s"] / parallel["median_wall_s"], 2),
              "parent_peak_mem_mb": round(peak / 1e6, 2), "child_peak_rss_mb": _child_peak_rss_mb(),
              "cprofile_top": buf.getvalue().splitlines()[:40]}
    out = Path("runs") / f"profile_{time.strftime('%Y%m%d_%H%M%S')}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2))
    for k in ("sequential", "parallel"):
        r = report[k]
        print(f"{k:<11} concurrency={r['concurrency']:<3} wall={r['median_wall_s']}s "
              f"p50={r['latency_p50_s']}s p95={r['latency_p95_s']}s runs/hour={r['runs_per_hour']}")
    print(f"speedup x{report['speedup']} | parent peak {report['parent_peak_mem_mb']} MB | "
          f"child peak RSS {report['child_peak_rss_mb']} MB | saved {out}")


if __name__ == "__main__":
    main()
