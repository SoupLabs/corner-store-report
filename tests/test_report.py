import unittest

from clean import build, clean_sales, match_item, parse_date
from report import analyze, write_report

PRICES = {"Coffee": 3.0, "Fruit cup": 4.5}


def row(receipt="1", date="2026-09-07", time="08:15", item="Coffee", price="3.00"):
    return {"receipt": receipt, "date": date, "time": time, "item": item, "price": price}


class Cleaning(unittest.TestCase):
    def test_each_kind_of_mess_is_fixed_and_counted(self):
        rows = [row(), row(), row("2", date="09/08/2026"), row("3", item="Cofee"), row("4", price="$3.00"), row("5", price="")]
        sales, fixes = clean_sales(rows, PRICES)
        self.assertEqual(len(sales), 5)
        self.assertEqual({s[4] for s in sales}, {"Coffee"})
        self.assertEqual({s[5] for s in sales}, {3.0})
        self.assertEqual(sales[1][1:3], ("2026-09-08", 1))
        self.assertEqual(sorted(fixes.values()), [1, 1, 1, 1, 1])

    def test_unclear_records_stop_the_program(self):
        with self.assertRaises(ValueError):
            match_item("Bagel", PRICES)
        with self.assertRaises(ValueError):
            parse_date("yesterday")
        with self.assertRaises(ValueError):
            clean_sales([row(), row(price="4.00")], PRICES)


class Report(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db, cls.fixes = build()
        cls.result = analyze(cls.db)

    def test_waste_matches_sales(self):
        """Two separate files should agree on how many of each item were sold."""
        mismatches = self.db.execute("""
            SELECT w.item, w.date, w.made - w.thrown_away AS expected, COUNT(s.receipt) AS actual
            FROM waste w LEFT JOIN sales s ON s.item = w.item AND s.date = w.date
            GROUP BY w.item, w.date HAVING expected != actual
        """).fetchall()
        self.assertEqual(mismatches, [])

    def test_profit_adds_up_without_sql(self):
        fruit = self.result["products"]["Fruit cup"]
        sold = self.db.execute("SELECT SUM(price), COUNT(*) FROM sales WHERE item = 'Fruit cup'").fetchone()
        made = self.db.execute("SELECT SUM(made) FROM waste WHERE item = 'Fruit cup'").fetchone()[0]
        self.assertAlmostEqual(fruit["profit"], (sold[0] - made * 2.40) / 8)

    def test_saved_report_is_up_to_date(self):
        from clean import HERE

        self.assertEqual((HERE / "REPORT.md").read_text(encoding="utf-8"), write_report(self.result, self.fixes))


if __name__ == "__main__":
    unittest.main()
