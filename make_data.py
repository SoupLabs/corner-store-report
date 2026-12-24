"""Invent eight weeks of records for a small shop, mistakes included.

The shop is not real. The files imitate what small businesses really have:
several people typing into spreadsheets, each in their own way.
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).parent / "data"
START = date(2026, 9, 7)  # a Monday
DAYS = 56

# name: (price, cost to make, typical sold per day, made per day, other spellings)
PRODUCTS = {
    "Coffee": (3.00, 0.70, 78, 0, ["coffee", "COFFEE", "Cofee"]),
    "Croissant": (3.25, 1.10, 26, 32, ["croissant", "Croisant"]),
    "Muffin": (2.75, 0.90, 20, 24, ["muffin", "Muffin "]),
    "Sandwich": (7.50, 3.60, 17, 21, ["sandwich", "Sandwhich"]),
    "Fruit cup": (4.50, 2.40, 7, 15, ["fruit cup", "Fruit Cup"]),
}
HOURS = range(7, 18)
WEEKDAY = [14, 18, 12, 7, 6, 11, 10, 6, 5, 6, 5]
WEEKEND = [3, 7, 14, 20, 21, 14, 8, 5, 4, 3, 1]


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    rng = random.Random(2026)
    sales, waste = [], []
    receipt = 1000
    for offset in range(DAYS):
        day = START + timedelta(days=offset)
        weekend = day.weekday() >= 5
        sold = dict.fromkeys(PRODUCTS, 0)
        for product, (price, _, typical, _, spellings) in PRODUCTS.items():
            for _ in range(max(0, round(rng.gauss(typical * (1.15 if weekend else 1), typical * 0.12)))):
                receipt += 1
                sold[product] += 1
                hour = rng.choices(HOURS, WEEKEND if weekend else WEEKDAY)[0]
                name = rng.choice(spellings) if rng.random() < 0.06 else product
                when = day.strftime("%m/%d/%Y") if rng.random() < 0.15 else day.isoformat()
                paid = "" if rng.random() < 0.01 else f"${price:.2f}" if rng.random() < 0.1 else f"{price:.2f}"
                row = [receipt, when, f"{hour:02}:{rng.randrange(60):02}", name, paid]
                sales.append(row)
                if rng.random() < 0.008:
                    sales.append(row)  # the same sale entered twice
        for product, (_, _, _, made, _) in PRODUCTS.items():
            if made:
                baked = max(made, sold[product])
                waste.append([day.isoformat(), product, baked, baked - sold[product]])
    rng.shuffle(sales)

    staff = []
    for weekday in range(7):
        for hour in HOURS:
            people = (3 if hour < 10 else 2) if weekday < 5 else (3 if hour >= 14 else 2)
            staff.append([weekday, hour, people])

    DATA.mkdir(exist_ok=True)
    write("sales.csv", ["receipt", "date", "time", "item", "price"], sales)
    write("waste.csv", ["date", "item", "made", "thrown_away"], waste)
    write("staff.csv", ["weekday", "hour", "people"], staff)
    write("products.csv", ["item", "price", "cost"], [[n, f"{p[0]:.2f}", f"{p[1]:.2f}"] for n, p in PRODUCTS.items()])


if __name__ == "__main__":
    main()
