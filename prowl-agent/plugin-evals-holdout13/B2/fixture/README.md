# Hall Bookings

The village hall committee lets the hall to local groups and for parties. People ring
or email the booking secretary, who runs this on their own laptop.

    go run . book 2027-01-14 10:00 11:30 "Parent and toddler group"
    go run . list 2027-01-14
    go run . cancel 3

`list` shows one day's bookings in time order.

The next release depends on one thing: the hall can never be double-booked. `book`
must refuse any booking that overlaps one already made for that day.
