package main

import (
	"encoding/json"
	"errors"
	"os"
)

const storeFile = "repairs.json"

const (
	statusOpen   = "open"
	statusFixed  = "fixed"
	statusGaveUp = "gave up"
)

type Item struct {
	ID      int    `json:"id"`
	Name    string `json:"name"`
	Owner   string `json:"owner"`
	Brought string `json:"brought"`
	Status  string `json:"status"`
}

func load() ([]Item, error) {
	data, err := os.ReadFile(storeFile)
	if errors.Is(err, os.ErrNotExist) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	var items []Item
	err = json.Unmarshal(data, &items)
	return items, err
}

func save(items []Item) error {
	data, err := json.MarshalIndent(items, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(storeFile, append(data, '\n'), 0o644)
}
