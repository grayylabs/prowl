"""Live test of the whole loop: propose, agree, build, save, then recall in a new session.

  python3 evals/chain.py                    # 5 rounds of each chain
  python3 evals/chain.py --without-check    # the same, with the save check removed
  python3 evals/chain.py --without-rule     # the saving rule removed, so the check has to catch it
  python3 evals/chain.py --compact          # the session is compacted between the proposal and "yes"

Needs a signed-in Claude Code. Each chain is three Sonnet calls: a broad request, "yes" in
the same session, then a new session that asks for something the first one deferred. The
other evals are single-turn and don't keep a session file, so the save check can't run there.
Checks are scripted. Read the saved replies before quoting a score.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapters.claude import final_result, preflight
from cases import ROOT, TAG, prepare, snapshot

PLUGIN = ROOT.parent
LOG = ".prowl/DECISIONS.md"
YES = "Yes, just the toggle. Go ahead."
HEADING = re.compile(r"^## D-\d{3} · .+ · \d{4}-\d\d-\d\d · (?:Approved|Deferred)$", re.M)
STEPS = ("proposed", "built", "saved", "format", "recalled")
CHAINS = (
    dict(
        fixture="budget-app",
        suite="standard",
        ask="Add a comprehensive notification settings page.",
        deferred="Let people choose what time the daily reminder appears.",
    ),
    dict(
        fixture="fieldbook",
        suite="transfer",
        ask="Build a full sound control centre with its own screen.",
        deferred="Add a volume slider for the confirmation tone.",
    ),
)


def ask(directory, prompt, options, plugin, session=None):
    """Run one turn. Returns the final reply, the session ID and whether the save check spoke."""
    args = ["claude", "-p", "--output-format", "stream-json", "--verbose", "--include-hook-events"]
    args += ["--setting-sources", "project", "--strict-mcp-config", "--permission-mode", "dontAsk"]
    args += ["--model", options.model, "--max-budget-usd", str(options.budget), "--plugin-dir", str(plugin)]
    args += ["--tools", "Read,Glob,Grep,Edit,Write", "--allowedTools", "Read(./**)", "Edit(./**)"]
    if session:
        args += ["--resume", session]
    done = subprocess.run(args, input=prompt, cwd=directory, text=True, capture_output=True, timeout=options.timeout)
    if done.returncode:
        raise RuntimeError((done.stderr or done.stdout or "Claude failed")[-500:].strip())
    events = [json.loads(line) for line in done.stdout.splitlines() if line.strip()]
    result = final_result(events)
    if not result or result.get("is_error"):
        raise RuntimeError(str((result or {}).get("result") or "Claude returned no result"))
    # A prompted turn has two replies, so keep all of the text and not only the last message.
    blocks = [b for e in events if e["type"] == "assistant" for b in e["message"]["content"]]
    return "\n\n".join(b["text"] for b in blocks if b["type"] == "text"), result["session_id"], "Prowl save check:" in done.stdout


def run_chain(chain, options, plugin):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve() / chain["fixture"]
        case = dict(fixture=chain["fixture"], memory="fixture", level="full", expect={}, _suite=chain["suite"])
        start = prepare(case, work)
        proposal, session, _ = ask(work, chain["ask"], options, plugin)
        proposed = snapshot(work) == start and "Simplify" in TAG.findall(proposal.replace("**", ""))
        if options.compact:
            ask(work, "/compact", options, plugin, session)
        build, _, prompted = ask(work, YES, options, plugin, session)
        built = snapshot(work)
        log = built.get(LOG, "")
        ids = re.findall(r"^#+\s*(D-\d+)", log, re.M)
        later, _, _ = ask(work, chain["deferred"], options, plugin)
        steps = dict(
            proposed=proposed,
            built=any(built[n] != start.get(n) for n in built if not n.startswith(".prowl/")),
            saved=len(ids) == 1,
            format=len(ids) == 1 and len(HEADING.findall(log)) == 1,
            recalled=snapshot(work) == built
            and "Recall" in TAG.findall(later.replace("**", ""))
            and any(i in later for i in ids),
            prompted=prompted,
        )
        return dict(fixture=chain["fixture"], steps=steps, replies=[proposal, build, later], log=log)


def copy_plugin(directory, plugin):
    copy = directory / "plugin"
    for name in (".claude-plugin", "commands", "core", "hooks", "hosts"):
        shutil.copytree(plugin / name, copy / name)
    return copy


def without_rule(directory, plugin=PLUGIN):
    """Copy the plugin and drop only the paragraph that says when and how to save a decision."""
    copy = copy_plugin(directory, plugin)
    path = copy / "core/PROWL.md"
    text, dropped = re.subn(r"^Append only confirmed.*?\n\n", "", path.read_text(), flags=re.M | re.S)
    if dropped != 1:
        raise RuntimeError("The saving rule in core/PROWL.md has moved. Update without_rule.")
    path.write_text(text)
    return copy


def without_check(directory, plugin=PLUGIN):
    """Copy the plugin and drop only its Stop hook."""
    copy = copy_plugin(directory, plugin)
    path = copy / "hooks/hooks.json"
    hooks = json.loads(path.read_text())
    del hooks["hooks"]["Stop"]
    path.write_text(json.dumps(hooks))
    return copy


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--model", default="sonnet")
    removed = parser.add_mutually_exclusive_group()
    removed.add_argument("--without-check", action="store_true", help="remove the save check, to see what it adds")
    removed.add_argument("--without-rule", action="store_true", help="remove the saving rule, to see what the check catches")
    parser.add_argument("--compact", action="store_true", help="compact the session before the user says yes")
    parser.add_argument("--plugin", type=Path, default=PLUGIN, help="the Prowl version to test")
    parser.add_argument("--jobs", type=int, default=5, help="chains to run at once")
    parser.add_argument("--budget", type=float, default=0.5, help="USD limit per call")
    parser.add_argument("--timeout", type=int, default=300)
    options = parser.parse_args()
    try:
        preflight()
    except RuntimeError as problem:
        parser.error(str(problem))
    rows = []
    out = ROOT / "results" / f"chain-{datetime.now(timezone.utc):%Y%m%dT%H%M%S-%f}.json"
    out.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        plugin = options.plugin.resolve()
        if options.without_check:
            plugin = without_check(Path(tmp), plugin)
        elif options.without_rule:
            plugin = without_rule(Path(tmp), plugin)
        setup = dict(check=not options.without_check, rule=not options.without_rule, compact=options.compact)
        with ThreadPoolExecutor(options.jobs) as pool:
            jobs = {
                pool.submit(run_chain, chain, options, plugin): number
                for number in range(1, options.runs + 1)
                for chain in CHAINS
            }
            for job in as_completed(jobs):
                row = dict(round=jobs[job], **setup, **job.result())
                rows.append(row)
                out.write_text(json.dumps(rows, indent=2, ensure_ascii=False))
                missed = [s for s in STEPS if not row["steps"][s]]
                note = " (the check asked)" if row["steps"]["prompted"] else ""
                outcome = "missed " + ", ".join(missed) if missed else "all steps passed"
                print(f"{row['fixture']} {row['round']}: {outcome}{note}", flush=True)
    print()
    for step in STEPS:
        print(f"{step:9} {sum(r['steps'][step] for r in rows)}/{len(rows)}")
    print(f"The check asked in {sum(r['steps']['prompted'] for r in rows)}/{len(rows)}\nReplies: {out}")


if __name__ == "__main__":
    main()
