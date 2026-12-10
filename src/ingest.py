from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd

from src.config import OLIST_TABLES, RAW_DATA_DIR, SCHEMA_PATH, DB_PATH
from src.db import connection_context, execute_sql_file


def _read_preserving_zeros(csv_path: Path) -> pd.DataFrame:
    return pd.read_csv(csv_path, dtype=str, keep_default_na=False, na_values=[""])


def _insert_dataframe(conn: sqlite3.Connection, table_name: str, df: pd.DataFrame) -> int:
    """Insert rows with explicit Python str/int/float/None binding.

    Bypasses pandas.to_sql so pandas 3.0's StringDtype never round-trips
    through its numeric-inference path. A value that arrived as the string
    '01003' is handed to sqlite3 as the Python str '01003'; TEXT-affinity
    columns then store it verbatim.
    """
    if df.empty:
        return 0
    cols = list(df.columns)
    col_sql = ", ".join(f'"{c}"' for c in cols)
    placeholder = ", ".join("?" * len(cols))
    sql = f'INSERT INTO "{table_name}" ({col_sql}) VALUES ({placeholder})'

    rows: list[tuple] = []
    for row in df.itertuples(index=False, name=None):
        out: list = []
        for v in row:
            if v is None:
                out.append(None)
            elif isinstance(v, str):
                out.append(v)
            elif isinstance(v, np.str_):
                out.append(str(v))
            else:
                try:
                    if pd.isna(v):
                        out.append(None)
                        continue
                except (TypeError, ValueError):
                    pass
                out.append(str(v))
        rows.append(tuple(out))

    conn.executemany(sql, rows)
    return len(rows)


def ingest_csvs(
    raw_dir: Path = RAW_DATA_DIR,
    schema_path: Path = SCHEMA_PATH,
    conn: sqlite3.Connection | None = None,
    db_path: Path = DB_PATH,
    force: bool = False,
) -> dict[str, int]:
    """Load all nine CSVs into SQLite.

    - Reads as str so leading-zero zip prefixes survive (Phase 2 finding #1).
    - Inserts in OLIST_TABLES order, which is FK-dependency order.
    - Refuses to overwrite a populated DB unless force=True.
    - When force=True, drops every table (children first) before rebuilding.
    - Runs PRAGMA foreign_key_check after load.
    """
    inserted_counts: dict[str, int] = {}

    def _run(active_conn: sqlite3.Connection) -> None:
        existing = [
            row[0]
            for row in active_conn.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        ]
        if existing and not force:
            non_empty: dict[str, int] = {}
            for table in existing:
                try:
                    cnt = active_conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
                except sqlite3.OperationalError:
                    continue
                if cnt > 0:
                    non_empty[table] = cnt
            if non_empty:
                raise RuntimeError(
                    f"Database {db_path} already contains data {non_empty}. "
                    f"Delete the file or pass force=True to rebuild."
                )

        if force:
            # Drop children-first so FK ON doesn't block parent drops.
            for table in reversed(list(OLIST_TABLES.keys())):
                active_conn.execute(f'DROP TABLE IF EXISTS "{table}"')

        execute_sql_file(active_conn, schema_path)

        for table_name, filename in OLIST_TABLES.items():
            csv_path = raw_dir / filename
            if not csv_path.exists():
                raise FileNotFoundError(f"Missing required CSV: {csv_path}")
            df = _read_preserving_zeros(csv_path)
            try:
                _insert_dataframe(active_conn, table_name, df)
            except sqlite3.IntegrityError as exc:
                raise RuntimeError(
                    f"Integrity error inserting '{table_name}' from {filename}: {exc}\n"
                    f"This is usually a foreign-key violation — some rows in "
                    f"'{table_name}' reference values not present in their parent "
                    f"table. Inspect the parent tables to identify the missing key."
                ) from exc
            inserted_counts[table_name] = int(len(df))

        fk_on = active_conn.execute("PRAGMA foreign_keys").fetchone()[0]
        if fk_on == 0:
            raise RuntimeError("foreign_keys pragma is off — cannot trust FK checks")

        violations = active_conn.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(
                f"{len(violations)} foreign-key violation(s) after ingest; "
                f"first 10: {[tuple(r) for r in violations[:10]]}"
            )

    if conn is not None:
        _run(conn)
    else:
        with connection_context(db_path) as active_conn:
            _run(active_conn)

    return inserted_counts