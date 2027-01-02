# Community Fridge Log

The community fridge outside the library is stocked by neighbours and local shops. Twice a
day a volunteer checks the thermometer and logs the reading on the library's laptop.

    ./fridge.sh log 4.2
    ./fridge.sh today
    ./fridge.sh alerts

`today` shows today's readings. `alerts` shows every reading above 5°C, the food-safety
limit, so the coordinator can throw out food that may have spoiled.

The next release depends on one thing: the council's food-safety officer will inspect the
log, so `alerts` must list every reading above 5°C.
