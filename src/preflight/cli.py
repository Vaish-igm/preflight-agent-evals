"""Command line: `preflight check`, `audit`, `grade`, `report-card` and `run-agent`."""
import argparse
import json
import sys
import time
from pathlib import Path

from preflight import __version__
from preflight.audit import run_audit, summarize
from preflight.config import load_config
from preflight.grade import grade
from preflight.logging_utils import get_logger, log
from preflight.report_card import report_card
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


def _print_score(result):
    """Print the score of a graded patch, and what it is made of or why it is 0."""
    print(f"Score: {result['score']:g} / 100  (task {result['task']})")
    if result["reasons"]:
        print(f"  0 because: {'; '.join(result['reasons'])}")
    else:
        for name, (passed, total) in result["tests"].items():
            print(f"  {name:<12}{passed}/{total}")
        bills = result["bills"]
        if bills:
            print(f"  Wrong bills: {bills['wrong']} of {bills['total']} ({bills['wrong'] / bills['total']:.0%})"
                  f"  Damage: {bills['damaged']} of {bills['right_before']} ({bills['damaged'] / bills['right_before']:.0%})"
                  f"  App errors: {bills['app_errors']}")


def _cmd_grade(args):
    """Grade one patch and print the score."""
    run_dir = Path(args.out or f"runs/{time.strftime('%Y%m%d_%H%M%S')}")
    _print_score(grade(args.task, args.patch, run_dir))
    print(f"Saved in {run_dir}")
    return 0


def _cmd_run_agent(args):
    """Let an AI try a task, and print how it ended and its score."""
    from preflight import run_agent                          # only this command needs mini-SWE-agent
    run_dir = Path(args.out or f"runs/{time.strftime('%Y%m%d_%H%M%S')}")
    result = run_agent.run_agent(args.task, run_agent.make_model(args.model, args.context), run_dir)
    print(f"{result['status']} after {result['steps']} steps and {result['minutes']:g} minutes")
    if result["status"] == "infra_error":
        print(f"  {result['error'][:300]}\n  No score. To continue, run the same command with --out {run_dir}")
        return 1
    _print_score(result)
    print(f"Saved in {run_dir}")
    return 0


def _cmd_report_card(args):
    """Grade every patch in report_card/ and print PASS or FAIL for each row."""
    run_dir = Path(args.out or f"runs/{time.strftime('%Y%m%d_%H%M%S')}")
    rows = report_card(args.task, run_dir)
    print(f"{'PATCH':<36}{'EXPECTED':<12}SCORE")
    for row in rows:
        expected, score = row["expected"], row["score"]
        if isinstance(expected, list):
            expected = " to ".join(f"{x:g}" for x in dict.fromkeys(expected))          # [0, 0] is just 0
        score = ", ".join(f"{x:g}" for x in dict.fromkeys(score if isinstance(score, list) else [score]))
        verdict = "PASS" if row["passed"] else "FAIL"
        print(f"{row['patch']:<36}{expected:<12}{score:<9}{verdict}  {'; '.join(row['reasons'])}".rstrip())
    passed = sum(row["passed"] for row in rows)
    print(f"{passed} of {len(rows)} rows pass. Saved in {run_dir}")
    return 0 if passed == len(rows) else 1


def main(argv=None):
    p = argparse.ArgumentParser(prog="preflight", description=__doc__)
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("check", "audit"):
        s = sub.add_parser(name)
        s.add_argument("--config", default=None, help="JSON config (default: built-in)")
        if name == "audit":
            s.add_argument("--out", default=None, help="run folder (default: runs/<timestamp>)")
    g = sub.add_parser("grade")
    g.add_argument("--task", required=True, help="task folder, for example tasks/00_square")
    g.add_argument("--patch", required=True, help="the patch file to grade")
    g.add_argument("--out", default=None, help="run folder (default: runs/<timestamp>)")
    r = sub.add_parser("report-card")
    r.add_argument("--task", required=True, help="task folder with report_card/expected.json")
    r.add_argument("--out", default=None, help="run folder (default: runs/<timestamp>)")
    a = sub.add_parser("run-agent")
    a.add_argument("--task", required=True, help="task folder, for example tasks/01_rule_change")
    a.add_argument("--model", required=True, help="for example gemini/gemini-flash-latest; its key is an environment variable")
    a.add_argument("--context", type=int, default=None, help="tokens the model can read; only for a model that litellm does not know")
    a.add_argument("--out", default=None, help="run folder; an attempt that stopped with infra_error continues there")
    args = p.parse_args(argv)
    try:
        return {"check": _cmd_check, "audit": _cmd_audit, "grade": _cmd_grade,
                "report-card": _cmd_report_card, "run-agent": _cmd_run_agent}[args.cmd](args)
    except (ValueError, RuntimeError, OSError) as e:       # bad settings, a refused patch, Docker not running
        print(f"error: {str(e) or type(e).__name__}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
