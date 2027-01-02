package main

import (
	"fmt"
	"os"
	"sort"
	"strconv"
	"strings"
	"time"
)

const dateLayout = "2006-01-02"

func main() {
	if len(os.Args) < 2 {
		usage()
	}
	items, err := load()
	check(err)
	args := os.Args[2:]

	switch os.Args[1] {
	case "add":
		need(args, 2)
		id := 1
		for _, it := range items {
			if it.ID >= id {
				id = it.ID + 1
			}
		}
		items = append(items, Item{ID: id, Name: args[0], Owner: args[1], Brought: time.Now().Format(dateLayout), Status: statusOpen})
		check(save(items))
		fmt.Printf("Logged #%d.\n", id)
	case "list":
		for _, it := range items {
			if len(args) > 0 && !strings.Contains(strings.ToLower(it.Owner), strings.ToLower(args[0])) {
				continue
			}
			fmt.Printf("#%d %s (%s), brought %s, %s\n", it.ID, it.Name, it.Owner, it.Brought, it.Status)
		}
	case "fixed", "gaveup":
		need(args, 1)
		status := statusFixed
		if os.Args[1] == "gaveup" {
			status = statusGaveUp
		}
		it := find(items, args[0])
		it.Status = status
		check(save(items))
		fmt.Printf("#%d: %s.\n", it.ID, status)
	case "waiting":
		var open []Item
		for _, it := range items {
			if it.Status == statusOpen {
				open = append(open, it)
			}
		}
		sort.SliceStable(open, func(i, j int) bool {
			if open[i].Brought != open[j].Brought {
				return open[i].Brought < open[j].Brought
			}
			return open[i].ID < open[j].ID
		})
		for _, it := range open {
			fmt.Printf("#%d %s (%s), waiting %d days\n", it.ID, it.Name, it.Owner, daysSince(it.Brought))
		}
	default:
		usage()
	}
}

func find(items []Item, arg string) *Item {
	id, err := strconv.Atoi(arg)
	if err == nil {
		for i := range items {
			if items[i].ID == id {
				return &items[i]
			}
		}
	}
	fail("No such item.")
	return nil
}

func daysSince(date string) int {
	then, err := time.Parse(dateLayout, date)
	check(err)
	today, err := time.Parse(dateLayout, time.Now().Format(dateLayout))
	check(err)
	return int(today.Sub(then).Hours() / 24)
}

func need(args []string, n int) {
	if len(args) < n {
		usage()
	}
}

func usage() {
	fail("Use one of: add ITEM OWNER, list [NAME], fixed ID, gaveup ID, waiting")
}

func check(err error) {
	if err != nil {
		fail(err.Error())
	}
}

func fail(msg string) {
	fmt.Fprintln(os.Stderr, msg)
	os.Exit(1)
}
