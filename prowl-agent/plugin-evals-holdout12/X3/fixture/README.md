# Repair Café Log

On the first Saturday of each month, neighbours bring broken things to St Anne's church
hall and volunteers try to mend them. A volunteer at the door logs each item on the hall's
laptop. Anything that can't be finished on the day waits for the next café.

    go run . add "Toaster" "Sam Okafor"
    go run . list
    go run . list Sam
    go run . fixed 3
    go run . gaveup 4
    go run . waiting

`list` shows every item, or only those brought by someone whose name contains the word
you give. `fixed` and `gaveup` close an item. `waiting` shows what is still open, oldest
first, so the volunteers start with the things that have waited longest.
