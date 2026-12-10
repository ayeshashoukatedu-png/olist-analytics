from pathlib import Path
import sqlite3
import pandas as pd

from src.config import QUERIES_DIR


def load_query_files(queries_dir: Path = QUERIES_DIR) -> list[Path]:
    if not queries_dir.exists():
        return []
    return sorted(p for p in queries_dir.glob("*.sql") if p.is_file())


def run_sql_query(conn: sqlite3.Connection, sql_path: Path) -> pd.DataFrame:
    query_sql = sql_path.read_text(encoding="utf-8").strip()
    if not query_sql:
        raise ValueError(f"Empty SQL query file: {sql_path}")
    return pd.read_sql_query(query_sql, conn)


def run_all_queries(
    conn: sqlite3.Connection,
    queries_dir: Path = QUERIES_DIR,
) -> dict[str, pd.DataFrame]:
    results: dict[str, pd.DataFrame] = {}
    for sql_file in load_query_files(queries_dir):
        results[sql_file.stem] = run_sql_query(conn, sql_file)
    return results