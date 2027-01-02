import json
from pathlib import Path

from flask import Flask, redirect, render_template, request

app = Flask(__name__)
STORE = Path("bookings.json")
BOATS = ("Heron", "Kestrel", "Osprey", "Plover", "Swift", "Teal")


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else []


def save(bookings):
    STORE.write_text(json.dumps(bookings, indent=2))


@app.get("/")
def index():
    return render_template("index.html", boats=BOATS, bookings=load())


@app.post("/book")
def book():
    bookings = load()
    new = {key: request.form[key].strip() for key in ("boat", "day", "half", "member")}
    if any(all(b[k] == new[k] for k in ("boat", "day", "half")) for b in bookings):
        return "That boat is already out then.", 409
    bookings.append(new)
    save(bookings)
    return redirect("/")
