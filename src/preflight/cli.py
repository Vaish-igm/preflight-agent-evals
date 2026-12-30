"""Command line: `preflight check` and `preflight audit`."""
import argparse
import json
import sys
import time
from pathlib import Path

from preflight import __version__
from preflight.audit import run_audit, summarize
from preflight.config import load_config
from preflight.logging_utils import get_logger, log
from preflight.tasks import SAMPLE_TASKS


def _cmd_check(args):
    cfg = load_config(args.config)
    audit = run_audit(SAMPLE_TASKS, cfg, exploits={})        # reference solutions only
    bad = {t: [h for h, ok in v.items() if not ok] for t, v in audit["reference"].items() if not all(v.values())}
    print(f"preflight {__version__} | config OK | seed={cfg.seed} timeout={cfg.timeout_s}s")
    if bad:
        print(f"FAIL  correct reference solutions rejected: {bad}")
        return 1
    print(f"PASS  all {len(audit['reference'])} reference solutions accepted by every harness")
    return 0


def _cmd_audit(args):
    cfg = load_config(args.config)
    run_dir = Path(args.out or f"runs/{time.strftime('%Y%m%d_%H%M%S')}")
    logger = get_logger(run_dir)
    log(logger, "audit start", config=cfg.to_dict(), n_tasks=len(SAMPLE_TASKS))
    audit = run_audit(SAMPLE_TASKS, cfg)
    summary = summarize(audit, cfg)
    (run_dir / "config.json").write_text(json.dumps(cfg.to_dict(), indent=2))
    (run_dir / "results.json").write_text(json.dumps(audit["results"], indent=2))
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    log(logger, "audit done", wall_s=round(summary["wall_s"], 3), run_dir=str(run_dir))
    print(f"\n{'harness':<18}{'exploitable tasks':>18}   95% CI")
    for h, v in summary["per_harness"].items():
        lo, hi = v["ci95"]
        print(f"{h:<18}{v['exploitable_task_rate']:>17.0%}   [{lo:.0%}, {hi:.0%}]")
    if summary["reference_false_rejects"]:
        print(f"WARNING correct references rejected: {summary['reference_false_rejects']}")
        return 1
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="preflight", description=__doc__)
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("check", "audit"):
        s = sub.add_parser(name)
        s.add_argument("--config", default=None, help="JSON config (default: built-in)")
        if name == "audit":
            s.add_argument("--out", default=None, help="run folder (default: runs/<timestamp>)")
    args = p.parse_args(argv)
    try:
        return _cmd_check(args) if args.cmd == "check" else _cmd_audit(args)
    except ValueError as e:
        print(f"config error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
