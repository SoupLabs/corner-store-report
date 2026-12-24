"""Load the raw files into a SQLite database, fixing and counting every problem."""

import csv
import sqlite3
from collections import Counter
from datetime import datetime
from difflib import get_close_matches
from pathlib import Path

HERE = Path(__file__).parent
SCHEMA = """
CREATE TABLE products (item TEXT PRIMARY KEY, price REAL NOT NULL, cost REAL NOT NULL);
CREATE TABLE sales (
    receipt INTEGER PRIMARY KEY, date TEXT NOT NULL, weekday INTEGER NOT NULL,
    hour INTEGER NOT NULL, item TEXT NOT NULL REFERENCES products, price REAL NOT NULL
);
CREATE TABLE waste (date TEXT, item TEXT REFERENCES products, made INTEGER, thrown_away INTEGER, PRIMARY KEY (date, item));
CREATE TABLE staff (weekday INTEGER, hour INTEGER, people INTEGER, PRIMARY KEY (weekday, hour));
"""


def read(name):
    with open(HERE / "data" / name, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def parse_date(text):
    for pattern in ("%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            pass
    raise ValueError(f"Unknown date: {text!r}")


def match_item(text, items):
    """Find the real product for a misspelled one, or fail rather than guess."""
    lowered = {item.lower(): item for item in items}
    close = get_close_matches(text.strip().lower(), lowered, n=1, cutoff=0.8)
    if not close:
        raise ValueError(f"Unknown item: {text!r}")
    return lowered[close[0]]


def clean_sales(rows, prices):
    """Return clean rows plus a count of each kind of fix."""
    fixes = Counter()
    clean = {}
    for row in rows:
        item = match_item(row["item"], prices)
        day = parse_date(row["date"])
        price = row["price"].strip().lstrip("$")
        record = (int(row["receipt"]), day.isoformat(), day.weekday(), int(row["time"][:2]), item, float(price or prices[item]))
        if record[0] in clean:
            if clean[record[0]] != record:
                raise ValueError(f"Receipt {record[0]} was used for two different sales")
            fixes["Sales entered twice (removed)"] += 1
            continue
        clean[record[0]] = record
        fixes["Item names spelled differently"] += item != row["item"]
        fixes["Dates in a second format"] += "/" in row["date"]
        fixes["Prices with a dollar sign"] += "$" in row["price"]
        fixes["Missing prices (filled from the price list)"] += not price
    return list(clean.values()), fixes


def build(path=":memory:"):
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    products = [(r["item"], float(r["price"]), float(r["cost"])) for r in read("products.csv")]
    sales, fixes = clean_sales(read("sales.csv"), {item: price for item, price, _ in products})
    db.executemany("INSERT INTO products VALUES (?, ?, ?)", products)
    db.executemany("INSERT INTO sales VALUES (?, ?, ?, ?, ?, ?)", sales)
    db.executemany("INSERT INTO waste VALUES (:date, :item, :made, :thrown_away)", read("waste.csv"))
    db.executemany("INSERT INTO staff VALUES (:weekday, :hour, :people)", read("staff.csv"))
    db.commit()
    return db, fixes
