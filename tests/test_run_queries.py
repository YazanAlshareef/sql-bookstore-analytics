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


if __name__ == "__main__":
    unittest.main()
