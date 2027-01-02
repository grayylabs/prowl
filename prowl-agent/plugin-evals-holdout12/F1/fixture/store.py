import json
import os

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "orders.json")


def load():
    if not os.path.exists(FILE):
        return []
    with open(FILE, encoding="utf-8") as f:
        return json.load(f)


def save(orders):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, indent=2, ensure_ascii=False)
        f.write("\n")
