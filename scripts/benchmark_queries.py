"""Benchmark per-query timing — Phase 8.

Usage: python scripts/benchmark_queries.py
Requires: data/olist.db (run `python run.py` first)
"""
import sys
import time
from pathlib import Path

# Allow imports from project root when running this file directly:
#   python scripts\benchmark_queries.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.analytics import load_query_files, run_sql_query
from src.config import DB_PATH
from src.db import get_connection


def main() -> int:
    if not DB_PATH.exists():
        print(f"[!] {DB_PATH} not found. Run `python run.py` first.", file=sys.stderr)
        return 1

    conn = get_connection(DB_PATH)
    query_files = load_query_files()
    timings = []

    print(f"{'query':40s} {'ms':>10s}  status")
    print("-" * 60)
    for sql_file in query_files:
        start = time.perf_counter()
        try:
            run_sql_query(conn, sql_file)
            elapsed = time.perf_counter() - start
            timings.append((sql_file.stem, elapsed, "ok"))
            print(f"{sql_file.stem:40s} {elapsed*1000:10.2f}  ok")
        except Exception as exc:
            elapsed = time.perf_counter() - start
            timings.append((sql_file.stem, elapsed, "FAILED"))
            print(f"{sql_file.stem:40s} {elapsed*1000:10.2f}  FAILED: {exc}")

    conn.close()
    print("-" * 60)
    total = sum(t[1] for t in timings)
    print(f"{'total':40s} {total*1000:10.2f}")
    slowest = sorted(timings, key=lambda x: x[1], reverse=True)[:3]
    print("\nslowest 3:")
    for name, elapsed, status in slowest:
        print(f"  {name}: {elapsed*1000:.2f} ms ({status})")
    return 0


if __name__ == "__main__":
    sys.exit(main())