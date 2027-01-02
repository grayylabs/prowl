# Parcel Log

A command-line log for the reception desk of a block of 40 flats. The desk has one
computer and one shared login. Whoever is on shift uses it.

    python parcels.py add 12 "Royal Mail"
    python parcels.py list
    python parcels.py collect 3
    python parcels.py overdue

Parcels are kept in `parcels.json`. `overdue` lists parcels nobody has collected
after seven days, so reception can ring the flat.
