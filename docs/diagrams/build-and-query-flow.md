# Build and query flow

## Sequence: run.ps1

```mermaid
sequenceDiagram
    actor User
    participant PS as run.ps1
    participant Seed as seed.py
    participant DB as bookstore.db
    participant Run as run_queries.py
    participant Q as queries/*.sql

    User->>PS: run
    PS->>Seed: python seed.py
    Seed->>DB: delete old file, connect
    Seed->>DB: PRAGMA foreign_keys = ON
    Seed->>DB: executescript(schema.sql)
    Seed->>DB: build(): insert rows
    Seed->>DB: check(): integrity, foreign keys, counts
    Seed-->>PS: exit code
    PS->>Run: python run_queries.py
    Run->>DB: open read-only
    loop each query file
        Run->>Q: read text before "Sample output"
        Run->>DB: execute SQL
        DB-->>Run: columns and rows
        Run-->>User: print up to 10 rows
    end
    Run-->>PS: exit 1 if any query failed
```

Caption: what happens when `run.ps1` runs, from rebuilding the database to printing query results. The script stops if `seed.py` fails.

## Flow: run_queries.py options

```mermaid
flowchart TD
    start(["python run_queries.py"]) --> exists{"bookstore.db exists?"}
    exists -- no --> msg["print: run python seed.py first, exit 1"]
    exists -- yes --> pick{"query numbers given?"}
    pick -- yes --> filter["keep files whose name starts with those numbers"]
    pick -- no --> all["use all queries/*.sql"]
    filter --> unknown{"unknown number?"}
    unknown -- yes --> err["print: no query numbered, exit 1"]
    unknown -- no --> run
    all --> run["run each query read-only"]
    run --> ok{"query error?"}
    ok -- yes --> fail["print FAIL, count it"]
    ok -- no --> show["print first 10 rows"]
    show --> write{"--write-samples?"}
    write -- yes --> rewrite["rewrite the sample output block in the .sql file"]
    write -- no --> done
    rewrite --> done
    fail --> done(["exit 1 if any failed, else 0"])
```

Caption: the decisions inside `main()` in `run_queries.py`.

Sources: [run.ps1](../../run.ps1), [seed.py](../../seed.py), [run_queries.py](../../run_queries.py), [schema.sql](../../schema.sql), [queries/](../../queries/)
