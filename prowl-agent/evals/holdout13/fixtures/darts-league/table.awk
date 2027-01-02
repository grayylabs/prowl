# Reads results lines: date|home|home legs|away|away legs
# Prints one line per team: team|played|won|drawn|lost|legs for|legs against|leg difference|points
BEGIN { FS = "|"; OFS = "|" }

function tally(team, legs_for, legs_against) {
    played[team]++
    lf[team] += legs_for
    la[team] += legs_against
    if (legs_for > legs_against) { won[team]++; points[team] += 2 }
    else if (legs_for == legs_against) { drawn[team]++; points[team] += 1 }
    else { lost[team]++ }
}

NF == 5 {
    tally($2, $3 + 0, $5 + 0)
    tally($4, $5 + 0, $3 + 0)
}

END {
    for (team in played)
        print team, played[team], won[team] + 0, drawn[team] + 0, lost[team] + 0,
              lf[team], la[team], lf[team] - la[team], points[team] + 0
}
