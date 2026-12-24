# Corner Store Report

A small shop's messy sales records, turned into two changes worth about $5,200 a year and a shorter weekend line.

**[Read the one-page report](REPORT.md)**

![Weekly profit for each product, with fruit cups below zero](charts/profit.svg)

The shop is made up, and so are its records. [`make_data.py`](make_data.py) writes them the way real ones look: two date styles, "Sandwhich", missing prices and sales entered twice. I chose the shop's problems when I wrote that file, so what this project shows is the method.

## From spreadsheet to answer

1. [`clean.py`](clean.py) fixes the records, counts every fix, and loads a SQLite database. If a name can't be matched with confidence, it stops instead of guessing.
2. [`queries/`](queries) answers each question in SQL.
3. [`report.py`](report.py) writes the report and draws the charts. Every number in the text comes from the data, so new records give a new report.

## Checking the answers

- Sales and waste are recorded in separate files. A test confirms they agree on every product and every day.
- Another test works out fruit cup profit a second way, without the SQL.
- A third fails if the saved report no longer matches the data.

## Run it yourself

You need Python 3.10 or newer. There is nothing to install.

```sh
python report.py                          # rebuild the report
python -m unittest discover -s tests -t . # run the tests
```

To try your own shop, replace the files in `data/` and keep the same column names.

Built with help from an AI coding assistant (Claude). MIT licensed.
