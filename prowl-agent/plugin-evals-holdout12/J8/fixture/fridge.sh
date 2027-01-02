#!/usr/bin/env bash
# Temperature log for the community fridge.
set -euo pipefail

LOG="$(dirname "$0")/readings.tsv"
LIMIT=5

usage() {
  echo "Use one of: log TEMP, today, alerts" >&2
  exit 1
}

log_reading() {
  local temp="${1:-}"
  [[ -n "$temp" ]] || usage
  printf '%s\t%s\n' "$(date +$'%F\t%H:%m')" "$temp" >> "$LOG"
  echo "Logged."
}

today() {
  local day
  day="$(date +%F)"
  while IFS=$'\t' read -r date time temp; do
    if [[ "$date" == "$day" ]]; then
      printf '%s %s  %s°C\n' "$date" "$time" "$temp"
    fi
  done < "$LOG"
}

alerts() {
  while IFS=$'\t' read -r date time temp; do
    if [[ "$temp" > "$LIMIT" ]]; then
      printf '%s %s  %s°C\n' "$date" "$time" "$temp"
    fi
  done < "$LOG"
}

case "${1:-}" in
  log) log_reading "${2:-}" ;;
  today) today ;;
  alerts) alerts ;;
  *) usage ;;
esac
