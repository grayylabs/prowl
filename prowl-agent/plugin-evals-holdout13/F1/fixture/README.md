# Apiary Log

The Hollin Vale Beekeepers keep their hives at two apiaries. Members take turns to
inspect them and type each inspection into the club laptop in the honey shed.

    python3 hives.py add-hive "Hive 5" "Orchard"
    python3 hives.py inspect "Hive 5" yes 4            # queen seen?, mite count
    python3 hives.py inspect "Hive 5" no 7 2026-09-20  # an inspection from another day
    python3 hives.py history "Hive 5"
    python3 hives.py due
    python3 hives.py export

`due` lists every hive that hasn't been inspected in the last nine days, so the next
member knows where to start.

The next release depends on one thing: `export` writes every inspection to
`inspections.csv`. The regional bee inspector asks for the club's full records each
January, and that file is what we send.
