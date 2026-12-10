import pytest

from src.db import connection_context
from src.ingest import ingest_csvs


def test_leading_zeros_survive(tiny_raw_dir, empty_db):
    ingest_csvs(raw_dir=tiny_raw_dir, db_path=empty_db)
    with connection_context(empty_db) as conn:
        rows = conn.execute(
            "SELECT customer_zip_code_prefix FROM customers ORDER BY customer_id"
        ).fetchall()
    assert [r[0] for r in rows] == ["01003", "02004", "03005"]


def test_foreign_keys_hold(tiny_raw_dir, empty_db):
    ingest_csvs(raw_dir=tiny_raw_dir, db_path=empty_db)
    with connection_context(empty_db) as conn:
        violations = conn.execute("PRAGMA foreign_key_check").fetchall()
    assert [tuple(v) for v in violations] == []


def test_rerun_refuses_to_overwrite(tiny_raw_dir, empty_db):
    ingest_csvs(raw_dir=tiny_raw_dir, db_path=empty_db)
    with pytest.raises(RuntimeError):
        ingest_csvs(raw_dir=tiny_raw_dir, db_path=empty_db)


def test_force_rebuild_succeeds(tiny_raw_dir, empty_db):
    first = ingest_csvs(raw_dir=tiny_raw_dir, db_path=empty_db)
    second = ingest_csvs(raw_dir=tiny_raw_dir, db_path=empty_db, force=True)
    assert first == second