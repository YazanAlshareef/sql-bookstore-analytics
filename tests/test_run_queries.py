"""Checks for run_queries.py. Run: python -m unittest discover tests"""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(*args):
    return subprocess.run([sys.executable, str(ROOT / "run_queries.py"), *args],
                          capture_output=True, text=True, cwd=ROOT)


class RunQueries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, str(ROOT / "seed.py")], check=True, capture_output=True, cwd=ROOT)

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


if __name__ == "__main__":
    unittest.main()
