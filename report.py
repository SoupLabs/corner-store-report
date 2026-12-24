"""Answer the owner's questions and write REPORT.md with its charts."""

import sqlite3

from clean import HERE, build

INK, SOFT, GRID, QUIET, STRONG = "#1d2b2a", "#5b6b69", "#dfe5e4", "#a9c4c0", "#0b6e63"
FONT = "font-family='system-ui, sans-serif'"


def query(db, name):
    db.row_factory = sqlite3.Row
    return [dict(row) for row in db.execute((HERE / "queries" / f"{name}.sql").read_text(encoding="utf-8"))]


def clock(hour):
    return f"{hour % 12 or 12} {'am' if hour < 12 else 'pm'}"


def svg(width, height, title, parts):
    return (
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {width} {height}' role='img' {FONT}>"
        f"<title>{title}</title><rect width='{width}' height='{height}' fill='#fff'/>"
        f"<text x='24' y='36' font-size='19' font-weight='650' fill='{INK}'>{title}</text>{''.join(parts)}</svg>\n"
    )


def column_chart(title, rows, highlight):
    """Columns with a few emphasized. `rows` is a list of (label, value)."""
    width, base, tall = 760, 310, 220
    top = 20
    slot = (width - 80) / len(rows)
    parts = []
    for tick in range(0, top + 1, 5):
        y = base - tick / top * tall
        parts.append(f"<line x1='56' x2='{width - 24}' y1='{y}' y2='{y}' stroke='{GRID}'/>")
        parts.append(f"<text x='46' y='{y + 4}' font-size='13' text-anchor='end' fill='{SOFT}'>{tick}</text>")
    for index, (label, value) in enumerate(rows):
        x, h = 56 + slot * (index + 0.5), value / top * tall
        color = STRONG if label in highlight else QUIET
        parts.append(f"<path d='M{x - 12:.1f} {base}v{-(h - 4):.1f}q0-4 4-4h16q4 0 4 4v{h - 4:.1f}z' fill='{color}'/>")
        parts.append(f"<text x='{x:.1f}' y='{base + 20}' font-size='13' text-anchor='middle' fill='{SOFT}'>{label}</text>")
        if label in highlight:
            parts.append(f"<text x='{x:.1f}' y='{base - h - 7:.1f}' font-size='13' text-anchor='middle' fill='{INK}'>{value:.0f}</text>")
    return svg(width, 350, title, parts)


def bar_chart(title, rows, highlight):
    """Horizontal bars that can run below zero."""
    width, zero, longest = 760, 170, 480
    biggest = max(value for _, value in rows)
    parts = []
    for index, (label, value) in enumerate(rows):
        y, length = 64 + index * 42, max(2, abs(value) / biggest * longest)
        x = zero if value >= 0 else zero - length
        color = STRONG if label in highlight else QUIET
        parts.append(f"<text x='24' y='{y + 16}' font-size='15' fill='{INK}'>{label}</text>")
        parts.append(f"<rect x='{x:.1f}' y='{y}' width='{length:.1f}' height='22' rx='3' fill='{color}'/>")
        text = f"${value:,.0f}" if value >= 0 else f"-${-value:,.0f}"
        parts.append(f"<text x='{zero + max(0, value) / biggest * longest + 8:.1f}' y='{y + 16}' font-size='15' fill='{INK}'>{text}</text>")
    bottom = 64 + len(rows) * 42 - 12
    parts.append(f"<line x1='{zero}' x2='{zero}' y1='56' y2='{bottom}' stroke='{SOFT}'/>")
    return svg(width, bottom + 20, title, parts)


def analyze(db):
    hours = query(db, "busy_hours")
    products = {p["item"]: p for p in query(db, "product_profit")}
    weekend = {h["hour"]: h for h in hours if h["day_type"] == "Weekend"}
    fruit_days = [d["sold"] for d in query(db, "enough_to_make") if d["item"] == "Fruit cup"]
    cost = db.execute("SELECT cost FROM products WHERE item = 'Fruit cup'").fetchone()["cost"]
    new_batch = max(fruit_days)
    weeks = len(fruit_days) / 7
    return {
        "weekend": weekend,
        "products": products,
        "sales": db.execute("SELECT COUNT(*) AS n FROM sales").fetchone()["n"],
        "days": len(fruit_days),
        "morning": sum(weekend[h]["sales_per_hour"] for h in range(9, 13)) / sum(weekend[h]["people"] for h in range(9, 13)),
        "afternoon": sum(weekend[h]["sales_per_hour"] for h in range(14, 18)) / sum(weekend[h]["people"] for h in range(14, 18)),
        "new_morning": sum(weekend[h]["sales_per_hour"] for h in range(9, 13)) / 12,
        "new_afternoon": sum(weekend[h]["sales_per_hour"] for h in range(14, 18)) / 8,
        "fruit_made": db.execute("SELECT MIN(made) AS n FROM waste WHERE item = 'Fruit cup'").fetchone()["n"],
        "fruit_batch": new_batch,
        "fruit_profit": products["Fruit cup"]["profit_before_waste"] - sum(new_batch - s for s in fruit_days) * cost / weeks,
        "waste_cost": sum(p["waste_cost"] for p in products.values()),
    }


def write_report(a, fixes):
    fruit = a["products"]["Fruit cup"]
    gain = a["fruit_profit"] - fruit["profit"]
    fixed = "\n".join(f"| {name} | {count:,} |" for name, count in fixes.most_common())
    table = "\n".join(
        f"| {p['item']} | ${p['profit_before_waste']:,.0f} | ${p['waste_cost']:,.0f} | {'-' if p['profit'] < 0 else ''}${abs(p['profit']):,.0f} | {p['share_thrown']:.0%} |"
        for p in a["products"].values()
    )
    return f"""# What should the shop change?

Based on {a["sales"]:,} sales over {a["days"]} days. **The shop and its records are made up** for this project.

## Do these two things

1. **Move one person from weekend afternoons to weekend mornings.** From 9 am to 1 pm each worker handles {a["morning"]:.0f} sales an hour. From 2 pm to 6 pm it's {a["afternoon"]:.0f}. Moving one person makes that {a["new_morning"]:.0f} and {a["new_afternoon"]:.0f}, with the same hours paid.
2. **Make {a["fruit_batch"]} fruit cups a day, not {a["fruit_made"]}.** Half are thrown away, so they lose ${-fruit["profit"]:.0f} a week. {a["fruit_batch"]} would have been enough on every one of the {a["days"]} days, and would earn ${a["fruit_profit"]:.0f} a week. That is about ${round(gain, -1):.0f} better each week, or ${round(gain * 52, -2):,.0f} a year.

## Weekend mornings are short of people

![Sales per worker each weekend hour, highest at 11 am](charts/weekend.svg)

Three people work weekend afternoons, when it's quiet. Two work the morning rush.

## Fruit cups lose money

![Weekly profit for each product, with fruit cups below zero](charts/profit.svg)

| Product | Weekly profit before waste | Cost of waste | Weekly profit | Thrown away |
| --- | --- | --- | --- | --- |
{table}

Food thrown away costs ${a["waste_cost"]:.0f} a week in total, and fruit cups are {fruit["waste_cost"] / a["waste_cost"]:.0%} of that. Coffee is made to order, so none is wasted.

## What had to be fixed first

| Problem in the records | Rows |
| --- | --- |
{fixed}

Nothing was guessed silently. A name, date or receipt that can't be matched with confidence stops the program.

## What this can't tell you

- Records only show what sold. If a line was so long that people left, they aren't counted, so weekend mornings may be busier than they look.
- Eight weeks in September and October won't show summer or holidays.
- Profit here is price minus ingredients. It leaves out wages and rent.
"""


def main():
    db, fixes = build()
    a = analyze(db)
    charts = HERE / "charts"
    charts.mkdir(exist_ok=True)
    weekend = [(clock(hour), row["sales_per_person"]) for hour, row in a["weekend"].items()]
    (charts / "weekend.svg").write_text(
        column_chart("Weekend sales per worker, each hour", weekend, {"9 am", "10 am", "11 am", "12 pm"}), encoding="utf-8")
    profit = [(p["item"], p["profit"]) for p in a["products"].values()]
    (charts / "profit.svg").write_text(bar_chart("Weekly profit after waste", profit, {"Fruit cup"}), encoding="utf-8")
    (HERE / "REPORT.md").write_text(write_report(a, fixes), encoding="utf-8")
    print("Wrote REPORT.md and 2 charts")


if __name__ == "__main__":
    main()
