# Tool Library

Volunteers at a community centre lend out drills, ladders and sanders. They share one
laptop at the desk and run this on it.

    node tools.js add "Belt sander"
    node tools.js list
    node tools.js lend 2 "Ines" 2027-01-20
    node tools.js back 2
    node tools.js away
    node tools.js overdue

`away` shows every tool that is out now, who has it and when it's due. `overdue` shows
the ones that should have come back already, so a volunteer can ring.
