#!/usr/bin/env bash
# Thursday darts league: results and the league table.
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")"

RESULTS=results.txt
LEGS=12 # every match is twelve legs

usage() {
    echo "Use: add HOME LEGS AWAY LEGS | table | results TEAM" >&2
    exit 1
}

add() {
    local home=$1 home_legs=$2 away=$3 away_legs=$4
    if [[ ! $home_legs =~ ^[0-9]+$ || ! $away_legs =~ ^[0-9]+$ ]]; then
        echo "Legs must be whole numbers." >&2
        exit 1
    fi
    home_legs=$((10#$home_legs))
    away_legs=$((10#$away_legs))
    if ((home_legs + away_legs != LEGS)); then
        echo "A match is $LEGS legs, but those add up to $((home_legs + away_legs))." >&2
        exit 1
    fi
    if [[ -z $home || -z $away || $home == "$away" || $home$away == *"|"* ]]; then
        echo "Give two different team names." >&2
        exit 1
    fi
    printf '%s|%s|%s|%s|%s\n' "$(date +%F)" "$home" "$home_legs" "$away" "$away_legs" >>"$RESULTS"
    echo "Saved: $home $home_legs - $away_legs $away"
}

table() {
    if [[ ! -s $RESULTS ]]; then
        echo "No results yet."
        return
    fi
    printf '%-16s %3s %3s %3s %3s %5s %4s\n' Team P W D L Legs Pts
    # Points first, then leg difference, then team name A-Z.
    awk -f table.awk "$RESULTS" |
        sort -t'|' -k9,9nr -k8,8nr -k1,1 |
        awk -F'|' '{ printf "%-16s %3d %3d %3d %3d %+5d %4d\n", $1, $2, $3, $4, $5, $8, $9 }'
}

results() {
    local team=$1
    [[ -s $RESULTS ]] || { echo "No results yet."; return; }
    awk -F'|' -v team="$team" '
        $2 == team || $4 == team { print $1 "  " $2 " " $3 " - " $5 " " $4; n++ }
        END { if (!n) print "No results for " team "." }
    ' "$RESULTS"
}

case "${1:-}" in
add) [[ $# -eq 5 ]] || usage; add "$2" "$3" "$4" "$5" ;;
table) [[ $# -eq 1 ]] || usage; table ;;
results) [[ $# -eq 2 ]] || usage; results "$2" ;;
*) usage ;;
esac
