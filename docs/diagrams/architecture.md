# Architecture

Components of the repo and how data moves between them.

```mermaid
flowchart LR
    schema["schema.sql<br/>8 STRICT tables, indexes"]
    seed["seed.py<br/>build(), check(), main()"]
    db[("bookstore.db<br/>SQLite, rebuilt each run")]
    queries["queries/01..20_*.sql<br/>20 analytics queries"]
    runner["run_queries.py<br/>main(), table()"]
    ps["run.ps1"]
    tests["tests/test_run_queries.py<br/>RunQueries"]
    ci[".github/workflows/ci.yml"]

    schema -->|executescript| seed
    seed -->|deletes and creates| db
    queries -->|read| runner
    db -->|read-only connection| runner
    runner -.->|"--write-samples rewrites sample output"| queries
    ps -->|runs first| seed
    ps -->|runs second| runner
    tests -->|runs seed.py and run_queries.py| seed
    tests --> runner
    ci -->|runs| seed
    ci --> runner
    ci -->|unittest| tests
```

Caption: the schema and seed script build `bookstore.db`, and the runner executes the 20 query files against it. The CI workflow runs the same steps directly, not through `run.ps1`.

Sources: [schema.sql](../../schema.sql), [seed.py](../../seed.py), [run_queries.py](../../run_queries.py), [run.ps1](../../run.ps1), [tests/test_run_queries.py](../../tests/test_run_queries.py), [ci.yml](../../.github/workflows/ci.yml), [queries/](../../queries/)
