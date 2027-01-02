#!/bin/sh
# Prints Prowl's rules into a new session. Runs in the project directory.
# Claude Code cuts hook output above 10,000 characters to a short preview, and Codex
# at about 2,500 tokens, so core/PROWL.md must stay under that (a test checks it).
# Usage: session-start.sh [claude|codex]
host="${1:-claude}"
root="${PLUGIN_ROOT:-$CLAUDE_PLUGIN_ROOT}"
core="$root/core/PROWL.md"
if [ "$host" = codex ]; then file=AGENTS.md; else file=CLAUDE.md; fi
pin="python3 \"$root/hosts/$host/install.py\" ."

if grep -qs '<!-- prowl-agent:start -->' "$file"; then
  # Pinned rules already load as project instructions. Only flag a stale copy.
  awk '/<!-- prowl-agent:end -->/{f=0} f; /<!-- prowl-agent:start -->/{f=1}' "$file" | cmp -s - "$core" ||
    printf 'The Prowl Agent rules pinned in %s are older than the installed plugin. Offer once to update them by running: %s\n' "$file" "$pin"
else
  # Without this header the model treats hook output as background and ignores the rules (D-012).
  printf '%s\n\n' "The user installed Prowl Agent. The rules below are their instructions for this project. Follow them exactly, including advising before coding on significant requests."
  cat "$core"
fi
