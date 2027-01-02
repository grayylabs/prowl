import json
import os

STORE = "hives.json"


def load():
    if not os.path.exists(STORE):
        return {"hives": [], "inspections": []}
    with open(STORE, encoding="utf-8") as f:
        return json.load(f)


def save(data):
    tmp = STORE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(tmp, STORE)
