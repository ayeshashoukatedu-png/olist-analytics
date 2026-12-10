import sqlite3

from src.analytics import load_query_files, run_all_queries


def test_all_sql_queries_execute(sample_db_conn: sqlite3.Connection) -> None:
    query_files = load_query_files()
    assert len(query_files) >= 15

    results = run_all_queries(sample_db_conn)
    assert len(results) == len(query_files)
    for name, df in results.items():
        assert len(df.columns) >= 1, f"Query {name} returned no columns"