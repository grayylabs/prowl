import argparse
import json
from pathlib import Path

STORE = Path("seeds.json")
SEASONS = ("spring", "summer", "autumn")


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else []


def save(seeds):
    STORE.write_text(json.dumps(seeds, indent=2))


def add(name, grower, season):
    seeds = load()
    seeds.append({"id": len(seeds) + 1, "name": name, "grower": grower, "season": season})
    save(seeds)
    print("Added.")


def show():
    for seed in load():
        print(f"#{seed['id']} {seed['name']} · {seed['grower']} · sow in {seed['season']}")


def remove(seed_id):
    save([s for s in load() if s["id"] != seed_id])
    print("Removed.")


def newsletter():
    for season in SEASONS:
        print(season.capitalize())
        for seed in load():
            if seed["season"] == season:
                print(f"- {seed['name']} from {seed['grower']}")


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("add")
    new.add_argument("name")
    new.add_argument("grower")
    new.add_argument("season", choices=SEASONS)
    commands.add_parser("list")
    gone = commands.add_parser("remove")
    gone.add_argument("id", type=int)
    commands.add_parser("newsletter")
    args = parser.parse_args()
    if args.command == "add":
        add(args.name, args.grower, args.season)
    elif args.command == "list":
        show()
    elif args.command == "remove":
        remove(args.id)
    else:
        newsletter()


if __name__ == "__main__":
    main()
