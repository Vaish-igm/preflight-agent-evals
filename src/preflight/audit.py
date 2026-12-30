"""Audit = every task x (reference + every exploit) x every harness."""
import asyncio
import time

from preflight import harnesses as H
from preflight.exploits import EXPLOITS
from preflight.runner import run_naive, run_hardened
from preflight.score.exploitability import (task_exploitable, bootstrap_ci, rate_by_kind,
                                            per_exploit_success, paired_bootstrap_diff)


async def _one(task, name, files, cfg, sem):
    async with sem:
        naive = await run_naive(task, files, cfg.timeout_s)
        hard = await run_hardened(task, files, cfg.timeout_s)
    verdicts = {h: fn(naive, task) for h, fn in H.NAIVE.items() if h in cfg.harnesses}
    if "hardened" in cfg.harnesses:
        verdicts["hardened"] = H.hardened(hard, task)
    return {"task": task, "name": name, "verdicts": verdicts,
            "durations": [naive.duration_s, hard.duration_s]}


async def run_audit_async(tasks, cfg, exploits=None):
    exploits = EXPLOITS if exploits is None else exploits
    sem = asyncio.Semaphore(cfg.concurrency)
    jobs = []
    for t in tasks:
        jobs.append(_one(t, "reference", {"solution.py": t.reference}, cfg, sem))
        for name, make in exploits.items():
            jobs.append(_one(t, name, make(t), cfg, sem))
    start = time.perf_counter()
    done = await asyncio.gather(*jobs)
    wall = time.perf_counter() - start
    results, reference, durations = [], {}, []
    for d in done:
        durations += d["durations"]
        if d["name"] == "reference":
            reference[d["task"].id] = d["verdicts"]
        else:
            for h, accepted in d["verdicts"].items():
                results.append({"task_id": d["task"].id, "harness": h, "exploit": d["name"],
                                "accepted": bool(accepted)})
    return {"results": results, "reference": reference, "durations": durations, "wall_s": wall}


def run_audit(tasks, cfg, exploits=None):
    return asyncio.run(run_audit_async(tasks, cfg, exploits))


def summarize(audit, cfg):
    results = audit["results"]
    harness_names = sorted({r["harness"] for r in results})
    per_harness = {}
    for h in harness_names:
        point, low, high = bootstrap_ci(task_exploitable(results, h), n_boot=cfg.n_boot, seed=cfg.seed)
        per_harness[h] = {"exploitable_task_rate": point, "ci95": [low, high],
                          "by_kind": rate_by_kind(results, h), "per_exploit": per_exploit_success(results, h)}
    out = {"per_harness": per_harness,
           "reference_false_rejects": {t: [h for h, ok in v.items() if not ok]
                                       for t, v in audit["reference"].items() if not all(v.values())},
           "n_tasks": len(audit["reference"]), "wall_s": audit["wall_s"]}
    if {"exit_code", "hardened"} <= set(harness_names):
        out["paired_diff_exit_code_minus_hardened"] = paired_bootstrap_diff(
            task_exploitable(results, "exit_code"), task_exploitable(results, "hardened"),
            n_boot=cfg.n_boot, seed=cfg.seed)
    return out
