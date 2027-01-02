import sys

from store import load, save


def add(name, loaf, qty):
    orders = load()
    number = max((o["id"] for o in orders), default=0) + 1
    orders.append({"id": number, "name": name, "loaf": loaf, "qty": int(qty)})
    save(orders)
    print(f"Order #{number} saved.")


def list_orders():
    for o in load():
        status = " (cancelled)" if o.get("cancelled") else ""
        print(f"#{o['id']} {o['name']}: {o['qty']} x {o['loaf']}{status}")


def cancel(number):
    orders = load()
    for o in orders:
        if o["id"] == int(number):
            o["cancelled"] = True
            save(orders)
            print(f"Order #{number} cancelled.")
            return
    sys.exit("No such order.")


def sheet():
    totals = {}
    for o in load():
        totals[o["loaf"]] = totals.get(o["loaf"], 0) + o["qty"]
    print("Bake sheet")
    for loaf, qty in sorted(totals.items()):
        print(f"{qty:>3}  {loaf}")


COMMANDS = {"add": add, "list": list_orders, "cancel": cancel, "sheet": sheet}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        sys.exit("Use one of: " + ", ".join(COMMANDS))
    COMMANDS[sys.argv[1]](*sys.argv[2:])
