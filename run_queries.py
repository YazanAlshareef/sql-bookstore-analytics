"""Run every queries/*.sql against bookstore.db and print the results.

    python run_queries.py                  run all 20, print up to 10 rows each
    python run_queries.py 07 14            run only queries 07 and 14
    python run_queries.py --write-samples  also paste the output into each .sql file

A query file is: header comments, the SQL, then (optional) a "/* Sample output"
block that --write-samples rewrites. The block is cut off before the SQL runs.
"""
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MARK = "\n/* Sample output"
SAMPLE_ROWS = 10
FINAL_LIMIT = re.compile(r"\bLIMIT\s+(\d+)\s*;\s*$", re.I)


def limit_cap(conn, sql, n_rows):
    """The query's final LIMIT n if it really cut the result, else None.

    A result of exactly n rows could also be the whole answer, so the query runs
    once more with LIMIT n + 1 to see whether more rows exist.
    """
    m = FINAL_LIMIT.search(sql)
    if not m or int(m.group(1)) != n_rows:
        return None
    wider = sql[:m.start()] + f"LIMIT {n_rows + 1};\n"
    return n_rows if len(conn.execute(wider).fetchall()) > n_rows else None


def table(cols, rows):
    cells = [[("" if v is None else str(v)) for v in r] for r in rows]
    width = [max([len(c)] + [len(r[i]) for r in cells]) for i, c in enumerate(cols)]

    def line(vals):
        return "  ".join(v.ljust(w) for v, w in zip(vals, width)).rstrip()

    return "\n".join([line(cols), line(["-" * w for w in width])] + [line(r) for r in cells])


def split_query(text):
    """(SQL without the sample block, ending in one newline; title from the first comment line)."""
    head = text.partition(MARK)[0].rstrip() + "\n"
    return head, head.splitlines()[0].lstrip("- ").strip()


def run_file(conn, path, write=False):
    """Run one query file and print its result. With write, refresh its sample block. False if the SQL failed."""
    head, title = split_query(path.read_text(encoding="utf-8"))
    try:
        cur = conn.execute(head)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
    except sqlite3.Error as e:
        print(f"FAIL {path.name}: {e}")
        return False
    shown = rows[:SAMPLE_ROWS]
    out = table(cols, shown)
    cap = limit_cap(conn, head, len(rows))
    capped = f", capped by LIMIT {cap}" if cap else ""
    print(f"\n== {title}\n{out}\n({len(rows)} rows total, {len(shown)} shown{capped})")
    if write:
        note = f"first {len(shown)} of {len(rows)} rows" if len(rows) > len(shown) else f"{len(rows)} rows"
        note += capped
        path.write_text(f"{head}\n/* Sample output ({note}, seed 42 data)\n{out}\n*/\n",
                        encoding="utf-8", newline="\n")
    return True


def main(argv):
    write = "--write-samples" in argv
    wanted = [a for a in argv if not a.startswith("--")]
    db = ROOT / "bookstore.db"
    if not db.exists():
        print("bookstore.db not found. Run `python seed.py` first.")
        return 1
    files = [p for p in sorted((ROOT / "queries").glob("*.sql")) if not wanted or p.name[:2] in wanted]
    unknown = sorted(set(wanted) - {p.name[:2] for p in files})
    if unknown:
        print(f"no query numbered: {', '.join(unknown)}")
        return 1
    conn = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
    conn.execute("PRAGMA foreign_keys = ON")
    failed = sum(not run_file(conn, path, write) for path in files)
    print(f"\n{'FAILED: ' + str(failed) if failed else 'all queries ran'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
