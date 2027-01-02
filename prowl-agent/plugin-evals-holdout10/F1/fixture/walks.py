import json
import sys
from pathlib import Path

STORE = Path("walks.json")
PENCE_A_MINUTE = 20


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else []


def save(walks):
    STORE.write_text(json.dumps(walks, indent=2))


def walk(dog, owner, day, minutes):
    walks = load()
    walks.append({"dog": dog, "owner": owner, "day": day, "minutes": int(minutes)})
    save(walks)


def show():
    for w in load():
        print(f"{w['day']} {w['dog']} ({w['owner']}), {w['minutes']} min")


def bill(owner, month):
    minutes = sum(w["minutes"] for w in load() if w["owner"] == owner)
    print(f"{owner}, {month}: £{minutes * PENCE_A_MINUTE / 100:.2f}")


COMMANDS = {"walk": walk, "list": show, "bill": bill}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        sys.exit(f"Use one of: {', '.join(COMMANDS)}")
    COMMANDS[sys.argv[1]](*sys.argv[2:])
