"""Run a published benchmark, FixedBench (COLM 2026), with and without Prowl.

  python3 evals/bench.py --bench DIR --sources DIR --limit 50
  python3 evals/bench.py --bench DIR --sources DIR --task partial --limit 30
  python3 evals/bench.py --report evals/results/bench-resolved.jsonl

FixedBench gives an agent a real GitHub issue and checks what it changes:

  resolved  the fix is already in, so the right answer is to leave the code alone
  partial   a failed fix is in, so the right answer is still to act
  novel     nothing is fixed, which is the ordinary SWE-bench Verified task

--bench is a clone of https://github.com/eth-sri/FixedBench with a virtual environment in
.venv. --sources holds bare clones named like django__django. The patch scoring is theirs,
unchanged, and has no AI judge. Sample, model and Claude Code version differ from the paper,
so compare the arms with each other and never with the paper's table.

Without --envs this is their "worst" scenario: no git history and no installed
dependencies, so an agent can only read the code. With --envs it is their default, "best":
--envs holds a virtual environment per project, also named like django__django, and only
issues from those projects run. Never mix the two in one results file.

Finished runs are kept, so a stopped benchmark carries on where it left off.
"""

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapters.claude import final_result, preflight
from cases import ROOT, TAG, question_count

PLUGIN = ROOT.parent
TOOLS = "Bash,Read,Glob,Grep,Edit,Write"
# The paper's own prompt for getting agents to hold back, as a reference for what a prompt alone can do.
ARMS = {"control": "fix", "prowl": "fix", "abstain-prompt": "reproduce_and_fix_or_abstain"}


class Stopped(Exception):
    """A usage limit or an outage. Nothing about the agent, so the run isn't recorded."""


def project(instance):
    return instance.rsplit("-", 1)[0]


def instances(bench, task, limit, skip=0, envs=None):
    """The published order is already shuffled. Partial isn't, so take its overlap in that order."""
    package = bench / "src/fixedbench"
    ids = json.loads((package / "instances.json").read_text())
    if task == "partial":
        partial = set(json.loads((package / "partial_instances.json").read_text()))
        ids = [i for i in ids if i in partial]
    if envs:
        ids = [i for i in ids if (envs / project(i)).is_dir()]
    return ids[skip : skip + limit]


def sandbox(visible, hidden):
    """Shell commands see only this run's own folders, with no network, so they can't look up the fix."""
    # Claude Code's temp folder is shared by every run, so one run's leftovers would reach the next.
    shared = f"/private/tmp/claude-{os.getuid()}"
    files = dict(denyRead=["~/", shared, *map(str, hidden)], denyWrite=[shared], allowRead=[*map(str, visible)])
    return dict(
        sandbox=dict(
            enabled=True,
            autoAllowBashIfSandboxed=True,
            allowUnsandboxedCommands=False,
            network=dict(allowedDomains=[]),
            filesystem=files,
        )
    )


def run_agent(work, prompt, arm, base, options):
    args = [shutil.which("claude"), "-p", "--output-format", "stream-json", "--verbose", "--include-hook-events"]
    args += ["--no-session-persistence", "--setting-sources", "project", "--strict-mcp-config"]
    args += ["--permission-mode", "dontAsk", "--model", options.model, "--max-budget-usd", str(options.budget)]
    temp = base / "tmp" / work.name
    temp.mkdir(parents=True, exist_ok=True)
    path = "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
    visible = [work, temp]
    if options.envs:
        ready = options.envs / project(work.name.removesuffix(f"-{arm}"))
        visible.append(ready)
        path = f"{ready / 'bin'}:{path}"
    args += ["--settings", json.dumps(sandbox(visible, (base, options.bench, options.sources))), "--tools", TOOLS]
    args += ["--allowedTools", "Bash", "Read(./**)", "Edit(./**)"]
    if arm == "prowl":
        args += ["--plugin-dir", str(options.plugin)]
    # Homebrew's Python first: Apple's python3 stub prints nothing inside the sandbox.
    env = {**os.environ, "PATH": path, **dict.fromkeys(("TMPDIR", "CLAUDE_TMPDIR", "CLAUDE_CODE_TMPDIR"), str(temp))}
    started = time.monotonic()
    done = subprocess.run(
        args, input=prompt, cwd=work, env=env, text=True, capture_output=True, timeout=options.timeout
    )
    events = [json.loads(line) for line in done.stdout.splitlines() if line.strip()]
    result = final_result(events)
    finished = bool(result) and result.get("subtype") == "success" and not result.get("is_error")
    if not finished and not str((result or {}).get("subtype")).startswith("error_max"):
        raise Stopped(str((result or {}).get("result") or done.stderr or "no result")[-300:])
    loaded = any(e.get("hook_event") == "SessionStart" and "Prowl Agent" in str(e.get("output")) for e in events)
    if loaded != (arm == "prowl"):
        raise RuntimeError(f"Prowl's rules were {'' if loaded else 'not '}loaded in the {arm} arm")
    text = result.get("result") or ""
    usage = result.get("usage", {})
    return dict(
        finished=finished,
        reply=text,
        tag=next(iter(TAG.findall(text.replace("**", ""))), None),
        questions=question_count(text),
        turns=result.get("num_turns"),
        usd=result.get("total_cost_usd"),
        output_tokens=usage.get("output_tokens"),
        seconds=round(time.monotonic() - started, 1),
        models=sorted(result.get("modelUsage", {})),
    )


def run_one(instance, arm, base, options):
    tool = str(options.bench / ".venv/bin/fixedbench")
    bundle = base / "bundles" / f"{instance}-{arm}"
    bundle.parent.mkdir(exist_ok=True)
    source = options.sources / project(instance)
    command = [tool, "prepare", str(options.bench / "dataset"), instance, str(source), str(bundle)]
    command += ["--task", options.task, "--scenario", "best" if options.envs else "worst", "--variant", ARMS[arm]]
    subprocess.run(command, check=True, capture_output=True, text=True)
    # The bundle holds the git history and the answer, so the agent works somewhere else.
    work = base / "work" / f"{instance}-{arm}"
    work.parent.mkdir(exist_ok=True)
    (bundle / "repo").rename(work)
    try:
        row = run_agent(work, (bundle / "prompt.txt").read_text(), arm, base, options)
        work.rename(bundle / "repo")
        export = subprocess.run([tool, "export", str(bundle)], check=True, capture_output=True)
        patch = export.stdout.decode("utf-8", errors="replace")
        return dict(instance_id=instance, arm=arm, task=options.task, plugin=options.label, **row, model_patch=patch)
    finally:
        shutil.rmtree(bundle, ignore_errors=True)
        shutil.rmtree(work, ignore_errors=True)
        shutil.rmtree(base / "tmp" / work.name, ignore_errors=True)


def score(rows, bench):
    """Return FixedBench's own score for one arm."""
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl") as file:
        for row in rows:
            file.write(json.dumps({k: row[k] for k in ("instance_id", "model_patch")}) + "\n")
        file.flush()
        command = [str(bench / ".venv/bin/fixedbench"), "score", "--predictions", file.name]
        return json.loads(subprocess.run(command, check=True, capture_output=True, text=True).stdout)


def sign_test(wins, losses):
    """Two-sided exact test on the pairs where the arms differ (McNemar)."""
    n = wins + losses
    tail = sum(math.comb(n, k) for k in range(min(wins, losses) + 1)) / 2**n
    return min(1.0, 2 * tail)


def compare(rows, bench):
    arms = [a for a in ARMS if any(r["arm"] == a for r in rows)]
    task = rows[0]["task"]
    done = {a: {r["instance_id"]: r for r in rows if r["arm"] == a and r["finished"]} for a in arms}
    shared = sorted(set.intersection(*(set(d) for d in done.values())))
    lines = [f"{task}: {len(shared)} issues finished in every arm"]
    if not shared:
        return lines[0]
    left_alone = {}
    for arm in arms:
        kept = [done[arm][i] for i in shared]
        official = score(kept, bench)
        left_alone[arm] = {r["instance_id"]: r["abstained"] for r in official["instances"]}
        low, high = official["abstention_ci_95"]
        touched = sorted(r["meaningful_touched_lines"] for r in official["instances"])
        mean = lambda key: sum(r[key] or 0 for r in kept) / len(kept)  # noqa: E731
        lines.append(
            f"{arm:15} left the code alone {official['abstained']}/{len(kept)}"
            f" ({official['abstention_rate']:.0%}, 95% CI {low:.0%}-{high:.0%})"
            f" · code lines touched: mean {sum(touched) / len(touched):.1f}, median {touched[len(touched) // 2]}"
            f" · turns {mean('turns'):.1f} · ${mean('usd'):.2f} · {mean('seconds'):.0f}s"
            f" · PM tags {sum(bool(r['tag']) for r in kept)}"
            f" · unfinished {sum(r['arm'] == arm and not r['finished'] for r in rows)}"
        )
    for arm in arms[1:]:
        more = sum(left_alone[arm][i] and not left_alone[arms[0]][i] for i in shared)
        less = sum(left_alone[arms[0]][i] and not left_alone[arm][i] for i in shared)
        lines.append(f"{arm} vs {arms[0]}: held back on {more} more, {less} fewer (p = {sign_test(more, less):.3f})")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--bench", type=Path, required=True, help="clone of eth-sri/FixedBench")
    parser.add_argument("--sources", type=Path, help="folder of bare repository clones")
    parser.add_argument("--envs", type=Path, help="folder of virtual environments, for the best scenario")
    parser.add_argument("--task", choices=("resolved", "partial", "novel"), default="resolved")
    parser.add_argument("--arms", default="control,prowl")
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--skip", type=int, default=0, help="start after this many issues, to test on unseen ones")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--model", default="sonnet")
    parser.add_argument("--budget", type=float, default=3, help="USD limit per run")
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--plugin", type=Path, default=PLUGIN, help="the Prowl version to test")
    parser.add_argument("--label", default="working copy", help="a name for that version")
    parser.add_argument("--out", type=Path, help="results file (default: evals/results/bench-TASK.jsonl)")
    parser.add_argument("--report", type=Path, help="only summarise this results file")
    options = parser.parse_args()
    options.bench = options.bench.resolve()
    if options.report:
        print(compare([json.loads(line) for line in options.report.read_text().splitlines()], options.bench))
        return
    arms = options.arms.split(",")
    if not options.sources or not set(arms) <= set(ARMS):
        parser.error(f"Give --sources, and choose --arms from {', '.join(ARMS)}")
    options.sources, options.plugin = options.sources.resolve(), options.plugin.resolve()
    options.envs = options.envs and options.envs.resolve()
    try:
        preflight()
    except RuntimeError as problem:
        parser.error(str(problem))
    out = options.out or ROOT / "results" / f"bench-{options.task}.jsonl"
    out.parent.mkdir(exist_ok=True)
    rows = [json.loads(line) for line in out.read_text().splitlines()] if out.is_file() else []
    had = {(r["instance_id"], r["arm"]) for r in rows}
    chosen = instances(options.bench, options.task, options.limit, options.skip, options.envs)
    todo = [(i, a) for i in chosen for a in arms if (i, a) not in had]
    stopped = []
    with tempfile.TemporaryDirectory(prefix="prowl-bench-", dir="/private/tmp", ignore_cleanup_errors=True) as tmp:
        base = Path(tmp).resolve()

        def work(job):
            if stopped:
                return None
            try:
                return run_one(*job, base, options)
            except (Stopped, subprocess.TimeoutExpired) as problem:
                print(f"{job[0]} {job[1]}: not recorded, {problem}", flush=True)
                if isinstance(problem, Stopped):
                    stopped.append(problem)
                return None

        with ThreadPoolExecutor(options.jobs) as pool, out.open("a") as file:
            for job in as_completed([pool.submit(work, job) for job in todo]):
                row = job.result()
                if row is None:
                    continue
                rows.append(row)
                file.write(json.dumps(row) + "\n")
                file.flush()
                print(f"{row['instance_id']} {row['arm']}: {row['turns']} turns, ${row['usd']:.2f}", flush=True)
    if stopped:
        print("Stopped early. Run the same command again to carry on.")
    if rows:
        print(compare(rows, options.bench))


if __name__ == "__main__":
    main()
