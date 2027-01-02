import json
import sys
from datetime import date
from pathlib import Path

STORE = Path("sales.json")


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else []


def save(sales):
    STORE.write_text(json.dumps(sales, indent=2))


def sell(item, quantity, price):
    quantity = int(quantity)
    if quantity < 1:
        sys.exit("Sell at least one.")
    sales = load()
    sales.append({"day": date.today().isoformat(), "item": item, "quantity": quantity, "price": float(price)})
    save(sales)
    print(f"Sold {quantity} x {item}.")


def today():
    sales = [s for s in load() if s["day"] == date.today().isoformat()]
    counts = {}
    for s in sales:
        counts[s["item"]] = counts.get(s["item"], 0) + s["quantity"]
    for item, count in counts.items():
        print(f"{item}: {count}")
    print(f"Taken: £{sum(s['quantity'] * s['price'] for s in sales):.2f}")


def everything():
    for s in load():
        print(f"{s['day']} {s['quantity']} x {s['item']} at £{s['price']:.2f}")


COMMANDS = {"sell": sell, "today": today, "all": everything}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        sys.exit(f"Use one of: {', '.join(COMMANDS)}")
    COMMANDS[sys.argv[1]](*sys.argv[2:])
