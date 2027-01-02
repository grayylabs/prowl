package main

import (
	"encoding/json"
	"errors"
	"os"
)

const storeFile = "bookings.json"

func load() ([]Booking, error) {
	raw, err := os.ReadFile(storeFile)
	if errors.Is(err, os.ErrNotExist) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	var bookings []Booking
	err = json.Unmarshal(raw, &bookings)
	return bookings, err
}

func save(bookings []Booking) error {
	raw, err := json.MarshalIndent(bookings, "", "  ")
	if err != nil {
		return err
	}
	tmp := storeFile + ".tmp"
	if err := os.WriteFile(tmp, append(raw, '\n'), 0o644); err != nil {
		return err
	}
	return os.Rename(tmp, storeFile)
}
