"""Checks for run_queries.py. Run: python -m unittest discover tests"""
import contextlib
import hashlib
import io
import re
import shutil
import subprocess
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import run_queries  # noqa: E402


def run(*args):
    return subprocess.run([sys.executable, str(ROOT / "run_queries.py"), *args],
                          capture_output=True, text=True, cwd=ROOT)


class RunQueries(unittest.TestCase):
    conn: sqlite3.Connection

    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, str(ROOT / "seed.py")], check=True, capture_output=True, cwd=ROOT)
        cls.conn = sqlite3.connect((ROOT / "bookstore.db").as_uri() + "?mode=ro", uri=True)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_unknown_number_fails(self):
        r = run("99")
        self.assertEqual(r.returncode, 1)
        self.assertIn("no query numbered: 99", r.stdout)

    def test_one_query_runs(self):
        r = run("02")
        self.assertEqual(r.returncode, 0)
        self.assertIn("all queries ran", r.stdout)

    def test_all_queries_run(self):
        r = run()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(r.stdout.count("rows total"), 20)

    def test_sample_output_matches(self):
        for path in sorted((ROOT / "queries").glob("*.sql")):
            head, mark, tail = path.read_text(encoding="utf-8").partition(run_queries.MARK)
            self.assertTrue(mark, path.name)
            cur = self.conn.execute(head.rstrip() + "\n")
            expected = run_queries.table([d[0] for d in cur.description],
                                         cur.fetchall()[:run_queries.SAMPLE_ROWS])
            sample = tail.split("\n", 1)[1].removesuffix("\n*/\n")
            self.assertEqual(sample, expected, path.name)

    def test_limit_cap_only_when_limit_cut_the_result(self):
        five = "WITH t(x) AS (VALUES (1),(2),(3),(4),(5)) SELECT x FROM t\n"
        self.assertEqual(run_queries.limit_cap(self.conn, five + "LIMIT 3;\n", 3), 3)
        self.assertIsNone(run_queries.limit_cap(self.conn, five + "LIMIT 5;\n", 5))  # exactly the whole answer
        self.assertIsNone(run_queries.limit_cap(self.conn, five + "LIMIT 9;\n", 5))  # fewer rows than the limit
        inner = "SELECT x FROM (SELECT 1 x LIMIT 1)\nORDER BY x;\n"
        self.assertIsNone(run_queries.limit_cap(self.conn, inner, 1))  # inner LIMIT only

    def test_capped_samples_are_labelled(self):
        r = run("14", "19")
        self.assertIn("(15 rows total, 10 shown, capped by LIMIT 15)", r.stdout)
        self.assertIn("(20 rows total, 10 shown, capped by LIMIT 20)", r.stdout)
        for name in ("02_top_books_by_revenue.sql", "06_top_customers.sql", "10_days_between_orders.sql",
                     "14_low_stock_reorder.sql", "17_books_bought_together.sql", "19_stock_ledger_best_seller.sql"):
            self.assertIn(", capped by LIMIT", (ROOT / "queries" / name).read_text(encoding="utf-8"), name)


    def test_queries_only_read(self):
        banned = re.compile(r"\b(insert|update|delete|drop|alter|create|attach|replace|pragma|vacuum)\b", re.I)
        for path in sorted((ROOT / "queries").glob("*.sql")):
            sql = run_queries.split_query(path.read_text(encoding="utf-8"))[0]
            code = re.sub(r"--[^\n]*", "", sql)
            code = re.sub(r"'[^']*'", "''", code)
            self.assertIsNone(banned.search(code), path.name)

    def test_read_only_connection_rejects_writes(self):
        with self.assertRaises(sqlite3.OperationalError):
            self.conn.execute("DELETE FROM books")

    def test_seed_is_deterministic(self):
        def digest(tmp):
            subprocess.run([sys.executable, str(Path(tmp) / "seed.py")], check=True, capture_output=True)
            with contextlib.closing(sqlite3.connect(Path(tmp) / "bookstore.db")) as c:
                return hashlib.sha256("\n".join(c.iterdump()).encode()).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:  # a copy, so the shared bookstore.db stays open and untouched
            for name in ("seed.py", "schema.sql"):
                shutil.copy(ROOT / name, tmp)
            self.assertEqual(digest(tmp), digest(tmp))

    def test_seed_data_is_synthetic(self):
        emails = [r[0] for r in self.conn.execute("SELECT email FROM customers")]
        self.assertTrue(emails and all(e.endswith("@example.com") for e in emails))
        isbns = [r[0] for r in self.conn.execute("SELECT isbn FROM books")]
        self.assertTrue(isbns and all(i.startswith("999") for i in isbns))

    def test_split_query_drops_sample_block(self):
        text = "-- Title here\nSELECT 1;\n\n/* Sample output (1 rows)\nx\n*/\n"
        self.assertEqual(run_queries.split_query(text), ("-- Title here\nSELECT 1;\n", "Title here"))

    def test_run_file_reports_bad_sql(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "99_bad.sql"
            path.write_text("-- Bad\nSELECT * FROM no_such_table;\n", encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                ok = run_queries.run_file(self.conn, path, write=True)
            self.assertFalse(ok)
            self.assertIn("FAIL 99_bad.sql: no such table: no_such_table", out.getvalue())
            self.assertEqual(path.read_text(encoding="utf-8"), "-- Bad\nSELECT * FROM no_such_table;\n")


if __name__ == "__main__":
    unittest.main()
