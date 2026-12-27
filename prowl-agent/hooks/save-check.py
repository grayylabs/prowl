"""Stop hook: asks Claude, once, to save a product decision the user made but nobody wrote down.

Reads Claude Code's hook input on stdin and only ever reads local files. It stays silent
unless Prowl advised on scope, the user replied, files changed after that reply and
.prowl/DECISIONS.md was not touched. It also speaks up when the entry just added to the
log reuses an ID. Any error means silence: a broken check must never hold up a session.
"""

import json
import os
import re
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

ADVICE = re.compile(r"^\W*PM\s*·\s*(?:Simplify|Defer|Recall)\b", re.M)
ENTRY = re.compile(r"^#+\s*D-(\d+)\b", re.M)
SKIP = {"node_modules", "vendor", "venv", "target", "dist", "build"}
MARK = "Prowl save check:"

UNSAVED = """{mark} you advised on scope, the user replied and files have changed since, but \
{log} has no record of it, so a later session won't know. If the user settled the \
question, append one entry to that file now, creating it if needed and leaving other entries alone:

## D-{next:03d} · Short title · {today} · Approved
Decision: what was agreed, and what was deferred or overridden
Why: the reason given
Approved by: user
Reconsider when: one specific condition that would reopen it

Use only what this conversation supports. Then say in one short sentence that it's saved. If the \
user hasn't settled it, change nothing and don't raise it again."""

REUSED = """{mark} the newest entry in {log} reuses D-{last:03d}. Give that newest \
entry the next unused ID, D-{next:03d}, and fix any reference to it that you wrote this session. \
Leave earlier entries as they are, then finish without further comment."""


def when(event):
    return datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00")).timestamp()


def read_session(path):
    """Return when the session started, Prowl last advised and the user first replied to that."""
    seen = dict(start=None, advised=None, replied=None, asked=False, reused=set())
    with open(path, encoding="utf-8", errors="replace") as lines:
        for line in lines:
            if MARK in line:
                seen["asked"] = True
                seen["reused"].update(int(n) for n in re.findall(r"reuses D-(\d+)", line))
            try:
                event = json.loads(line)
            except ValueError:
                continue
            kind = event.get("type")
            if kind not in ("user", "assistant") or "timestamp" not in event:
                continue
            seen["start"] = seen["start"] or when(event)
            if any(event.get(k) for k in ("isMeta", "isSidechain", "isCompactSummary")):
                continue
            if (event.get("origin") or {}).get("kind", "human") != "human":
                continue  # a finished background task, not the user answering
            content = (event.get("message") or {}).get("content") or []
            blocks = [dict(type="text", text=content)] if isinstance(content, str) else content
            for block in blocks:
                if kind == "user" and block.get("type") == "text":
                    if seen["advised"] and not seen["replied"]:
                        seen["replied"] = when(event)
                elif block.get("type") == "text" and ADVICE.search(block["text"]):
                    seen.update(advised=when(event), replied=None, asked=False)
    return seen


def project_files(root):
    """List the project's own files: what git knows about, or a bounded walk without git."""
    try:
        listed = subprocess.run(
            ["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=root, capture_output=True, timeout=5
        )
        if listed.returncode == 0:
            return [root / os.fsdecode(name) for name in listed.stdout.split(b"\0") if name]
    except (OSError, subprocess.TimeoutExpired):
        pass
    found = []
    for folder, folders, names in os.walk(root):
        folders[:] = [f for f in folders if not f.startswith(".") and f not in SKIP]
        found += [Path(folder, name) for name in names]
        if len(found) > 5000:  # shortcut: a very large project outside git may be missed
            break
    return found


def changed(root, since):
    # Read from disk, not the transcript: agents often edit through a shell or a subagent.
    files = (f for f in project_files(root) if ".prowl" not in f.relative_to(root).parts)
    return any(f.is_file() and f.stat().st_mtime > since for f in files)


def memory_home(cwd, project):
    """Find the folder whose .prowl/ is in use. A session can start above or below it."""
    nearby = [cwd, project, *(found.parent for found in project.glob("*/.prowl"))]
    homes = [folder for folder in nearby if (folder / ".prowl").is_dir()]
    logs = [folder / ".prowl/DECISIONS.md" for folder in homes]
    written = [log for log in logs if log.is_file()]
    if written:
        return max(written, key=lambda log: log.stat().st_mtime).parent.parent
    return homes[0] if homes else project


def message(event):
    if event.get("stop_hook_active") or event.get("background_tasks"):
        return None
    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event["cwd"])
    root = memory_home(Path(event["cwd"]), project)
    product, log = root / ".prowl/PRODUCT.md", root / ".prowl/DECISIONS.md"
    if product.is_file() and re.search(r"^enabled:\s*false\b", product.read_text(encoding="utf-8"), re.M):
        return None
    seen = read_session(os.path.expanduser(event["transcript_path"]))
    ids = [int(n) for n in ENTRY.findall(log.read_text(encoding="utf-8"))] if log.is_file() else []
    saved = log.stat().st_mtime if log.is_file() else 0
    shown = os.path.relpath(log, event["cwd"])
    fields = dict(mark=MARK, log=shown, next=max(ids, default=0) + 1, today=date.today().isoformat())

    if ids and saved > (seen["start"] or saved) and ids[-1] in ids[:-1] and ids[-1] not in seen["reused"]:
        return REUSED.format(last=ids[-1], **fields)
    if not seen["replied"] or seen["asked"] or saved > seen["advised"]:
        return None
    if changed(root, seen["replied"]):
        return UNSAVED.format(**fields)
    return None


def main():
    try:
        text = message(json.load(sys.stdin))
    except Exception:
        return
    if text:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "Stop", "additionalContext": text}}))


if __name__ == "__main__":
    main()
