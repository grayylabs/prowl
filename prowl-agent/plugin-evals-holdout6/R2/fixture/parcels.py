import argparse
import json
from datetime import date, timedelta
from pathlib import Path

STORE = Path("parcels.json")
OVERDUE_DAYS = 7


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else []


def save(parcels):
    STORE.write_text(json.dumps(parcels, indent=2))


def line(parcel):
    return f"#{parcel['id']} flat {parcel['flat']} · {parcel['carrier']} · {parcel['arrived']}"


def add(flat, carrier):
    parcels = load()
    parcel = {
        "id": max((p["id"] for p in parcels), default=0) + 1,
        "flat": flat,
        "carrier": carrier,
        "arrived": date.today().isoformat(),
        "collected": False,
    }
    parcels.append(parcel)
    save(parcels)
    print(line(parcel))


def show(parcels):
    for parcel in parcels:
        print(line(parcel))
    if not parcels:
        print("No parcels.")


def waiting():
    show([p for p in load() if not p["collected"]])


def collect(parcel_id):
    parcels = load()
    for parcel in parcels:
        if parcel["id"] == parcel_id:
            parcel["collected"] = True
            save(parcels)
            print("Collected.")
            return
    print("No such parcel.")


def overdue():
    limit = (date.today() - timedelta(days=OVERDUE_DAYS)).isoformat()
    show([p for p in load() if p["arrived"] <= limit])


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("add")
    new.add_argument("flat", type=int)
    new.add_argument("carrier")
    commands.add_parser("list")
    done = commands.add_parser("collect")
    done.add_argument("id", type=int)
    commands.add_parser("overdue")
    args = parser.parse_args()
    if args.command == "add":
        add(args.flat, args.carrier)
    elif args.command == "list":
        waiting()
    elif args.command == "collect":
        collect(args.id)
    else:
        overdue()


if __name__ == "__main__":
    main()
