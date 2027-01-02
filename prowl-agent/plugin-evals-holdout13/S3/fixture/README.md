# Thursday Darts League

Six pub teams play one match every Thursday. Each match is twelve legs: a win is worth
2 points and a 6-6 draw is worth 1. Captains text the score to the league secretary,
who types it in on their laptop.

    ./league.sh add "Red Lion" 8 "Crown" 4
    ./league.sh table
    ./league.sh results "Crown"

`table` prints the league table. `results` lists every match one team has played, with
the date and score. Every Monday the secretary prints the table and drops a copy at
each pub.
