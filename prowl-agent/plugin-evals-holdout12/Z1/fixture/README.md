# Allotment Waiting List

The secretary of Elm Lane Allotment Society keeps the waiting list for its 40 plots on
their own laptop. When a plot comes free, they offer it to whoever has waited longest,
by phone or by email.

    ruby waitlist.rb add "Dev Sharma" dev@example.com
    ruby waitlist.rb list
    ruby waitlist.rb next
    ruby waitlist.rb remove 7

`list` shows everyone in the order they'll be offered a plot. `next` shows who to offer
the next free plot to. `remove` takes someone off when they accept a plot or drop out.
