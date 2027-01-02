# Dog Walks

One dog walker keeps her walks here, on her own laptop, and bills each owner at the end
of the month.

    python walks.py walk Biscuit "Mr Osei" 2027-01-04 45
    python walks.py list
    python walks.py bill "Mr Osei" 2027-01

Walks are in minutes and cost 20p a minute.

The next release depends on one thing: `bill` charges an owner for the walks in that
month and no others.
