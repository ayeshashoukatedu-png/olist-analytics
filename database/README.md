# database/

This project keeps its schema and DB-connection code in two places
by convention:

- `sql/schema.sql` — the DDL (all nine tables, PKs, FKs)
- `src/db.py` — the connection factory and transactional context manager

If you prefer the `database/schema.sql` + `database/connection.py`
convention, these two files can be moved or symlinked. The pipeline
imports them from their current locations via `src/config.py`, so any
move must update `SCHEMA_PATH` and the imports in `src/db.py`.

This `database/` folder exists so readers familiar with the standard
layout find a pointer rather than a missing directory.