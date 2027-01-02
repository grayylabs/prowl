package main

import (
	"fmt"
	"os"
	"sort"
	"strconv"
	"time"
)

type Booking struct {
	ID    int    `json:"id"`
	Day   string `json:"day"`
	Start string `json:"start"`
	End   string `json:"end"`
	Who   string `json:"who"`
}

func clock(s string) (string, error) {
	t, err := time.Parse("15:04", s)
	if err != nil {
		return "", fmt.Errorf("%q isn't a time like 09:30", s)
	}
	return t.Format("15:04"), nil
}

func clashes(bookings []Booking, b Booking) bool {
	for _, o := range bookings {
		if o.Day == b.Day && o.Start == b.Start {
			return true
		}
	}
	return false
}

func book(day, start, end, who string) {
	if _, err := time.Parse("2006-01-02", day); err != nil {
		fmt.Fprintf(os.Stderr, "%q isn't a date like 2027-01-14\n", day)
		os.Exit(1)
	}
	start, err := clock(start)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	end, err = clock(end)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	if end <= start {
		fmt.Fprintln(os.Stderr, "A booking has to end after it starts.")
		os.Exit(1)
	}
	bookings, err := load()
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	b := Booking{ID: 1, Day: day, Start: start, End: end, Who: who}
	for _, o := range bookings {
		if o.ID >= b.ID {
			b.ID = o.ID + 1
		}
	}
	if clashes(bookings, b) {
		fmt.Fprintln(os.Stderr, "The hall is already booked then.")
		os.Exit(1)
	}
	if err := save(append(bookings, b)); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	fmt.Printf("Booked #%d for %s.\n", b.ID, who)
}

func list(day string) {
	bookings, err := load()
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	sort.Slice(bookings, func(i, j int) bool { return bookings[i].Start < bookings[j].Start })
	found := false
	for _, b := range bookings {
		if b.Day == day {
			fmt.Printf("#%d %s-%s %s\n", b.ID, b.Start, b.End, b.Who)
			found = true
		}
	}
	if !found {
		fmt.Println("Nothing booked.")
	}
}

func cancel(idText string) {
	id, err := strconv.Atoi(idText)
	if err != nil {
		fmt.Fprintf(os.Stderr, "%q isn't a booking number\n", idText)
		os.Exit(1)
	}
	bookings, err := load()
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	kept := bookings[:0]
	for _, b := range bookings {
		if b.ID != id {
			kept = append(kept, b)
		}
	}
	if err := save(kept); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	fmt.Printf("Cancelled #%d.\n", id)
}

func main() {
	args := os.Args[1:]
	switch {
	case len(args) == 5 && args[0] == "book":
		book(args[1], args[2], args[3], args[4])
	case len(args) == 2 && args[0] == "list":
		list(args[1])
	case len(args) == 2 && args[0] == "cancel":
		cancel(args[1])
	default:
		fmt.Fprintln(os.Stderr, "Use: book DAY START END WHO | list DAY | cancel ID")
		os.Exit(1)
	}
}
