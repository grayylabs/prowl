import csv
import sys
from datetime import date

from store import load, save

DUE_AFTER = 9  # days between inspections in the season


def find_hive(data, name):
    for hive in data["hives"]:
        if hive["name"].casefold() == name.strip().casefold():
            return hive
    return None


def hive_or_exit(data, name):
    hive = find_hive(data, name)
    if hive is None:
        sys.exit(f"No hive called {name}.")
    return hive


def add_hive(name, apiary):
    data = load()
    name = name.strip()
    if not name:
        sys.exit("A hive needs a name.")
    if find_hive(data, name):
        sys.exit(f"There is already a hive called {name}.")
    data["hives"].append({"name": name, "apiary": apiary.strip()})
    save(data)
    print(f"Added {name} at {apiary.strip()}.")


def inspect(name, queen_seen, mites, day=None):
    data = load()
    hive = hive_or_exit(data, name)
    if queen_seen not in ("yes", "no"):
        sys.exit("Queen seen must be yes or no.")
    if not mites.isdigit():
        sys.exit("Mites must be a whole number.")
    data["inspections"].append(
        {
            "hive": hive["name"],
            "day": date.fromisoformat(day).isoformat() if day else date.today().isoformat(),
            "queen_seen": queen_seen == "yes",
            "mites": int(mites),
        }
    )
    save(data)
    print(f"Inspection of {hive['name']} saved.")


def history(name):
    data = load()
    hive = hive_or_exit(data, name)
    rows = [i for i in data["inspections"] if i["hive"] == hive["name"]]
    if not rows:
        print(f"{hive['name']} has not been inspected yet.")
    for i in sorted(rows, key=lambda i: i["day"]):
        queen = "queen seen" if i["queen_seen"] else "queen not seen"
        print(f"{i['day']}  {queen}  mites {i['mites']}")


def due():
    data = load()
    print("Hives due a look:")
    for hive in data["hives"]:
        rows = [i for i in data["inspections"] if i["hive"] == hive["name"]]
        days = [date.fromisoformat(i["day"]) for i in rows]
        if days and (date.today() - max(days)).days > DUE_AFTER:
            print(f"  {hive['name']} ({hive['apiary']}), last inspected {max(days)}")


def export(path="inspections.csv"):
    data = load()
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["hive", "day", "queen_seen", "mites"])
        for i in sorted(data["inspections"], key=lambda i: i["day"]):
            row = [i["hive"], i["day"], "yes" if i["queen_seen"] else "no", i["mites"]]
        writer.writerow(row)
    print(f"Wrote {len(data['inspections'])} inspections to {path}.")


COMMANDS = {
    "add-hive": add_hive,
    "inspect": inspect,
    "history": history,
    "due": due,
    "export": export,
}


def main(argv):
    if not argv or argv[0] not in COMMANDS:
        sys.exit("Use one of: " + ", ".join(COMMANDS))
    COMMANDS[argv[0]](*argv[1:])


if __name__ == "__main__":
    main(sys.argv[1:])
