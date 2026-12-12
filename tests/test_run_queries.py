"""Checks for run_queries.py. Run: python -m unittest discover tests"""
import subprocess
import sqlite3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import run_queries  # noqa: E402


def run(*args):
    return subprocess.run([sys.executable, str(ROOT / "run_queries.py"), *args],
                          capture_output=True, text=True, cwd=ROOT)


class RunQueries(unittest.TestCase):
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
        self.assertEqual(run_queries.limit_cap("SELECT 1\nLIMIT 15;\n", 15), 15)
        self.assertIsNone(run_queries.limit_cap("SELECT 1\nLIMIT 15;\n", 7))  # fewer rows than the limit
        self.assertIsNone(run_queries.limit_cap("SELECT x FROM (SELECT 1 x LIMIT 1)\nORDER BY x;\n", 1))  # inner LIMIT only

    def test_capped_samples_are_labelled(self):
        r = run("14", "19")
        self.assertIn("(15 rows total, 10 shown, capped by LIMIT 15)", r.stdout)
        self.assertIn("(20 rows total, 10 shown, capped by LIMIT 20)", r.stdout)
        for name in ("14_low_stock_reorder.sql", "19_stock_ledger_best_seller.sql"):
            self.assertIn(", capped by LIMIT", (ROOT / "queries" / name).read_text(encoding="utf-8"), name)


if __name__ == "__main__":
    unittest.main()
