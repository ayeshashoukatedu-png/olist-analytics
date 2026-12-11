"""Audit which SQL features each query file uses — Phase 4 verification.

Usage: python scripts/audit_sql_features.py
"""
import re
import sys
from pathlib import Path

# Allow imports from project root when running this file directly:
#   python scripts\audit_sql_features.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.analytics import load_query_files

FEATURES = {
    "INNER JOIN": re.compile(r"\bJOIN\b", re.I),
    "LEFT JOIN": re.compile(r"\bLEFT\s+JOIN\b", re.I),
    "CTE (WITH)": re.compile(r"\bWITH\b", re.I),
    "Recursive CTE": re.compile(r"\bWITH\s+RECURSIVE\b", re.I),
    "GROUP BY": re.compile(r"\bGROUP\s+BY\b", re.I),
    "HAVING": re.compile(r"\bHAVING\b", re.I),
    "Subquery": re.compile(r"\(\s*SELECT\b", re.I),
    "CASE": re.compile(r"\bCASE\b", re.I),
    "ROW_NUMBER": re.compile(r"\bROW_NUMBER\s*\(", re.I),
    "RANK": re.compile(r"\bRANK\s*\(", re.I),
    "DENSE_RANK": re.compile(r"\bDENSE_RANK\s*\(", re.I),
    "LAG": re.compile(r"\bLAG\s*\(", re.I),
    "LEAD": re.compile(r"\bLEAD\s*\(", re.I),
    "PARTITION BY": re.compile(r"\bPARTITION\s+BY\b", re.I),
    "Running total (SUM OVER)": re.compile(r"SUM\s*\([^)]+\)\s+OVER", re.I),
    "Moving avg (AVG OVER)": re.compile(r"AVG\s*\([^)]+\)\s+OVER", re.I),
    "PERCENT_RANK": re.compile(r"\bPERCENT_RANK\s*\(", re.I),
    "NTILE": re.compile(r"\bNTILE\s*\(", re.I),
}

def main() -> int:
    qfiles = load_query_files()
    if not qfiles:
        print("[!] No queries found in sql/queries/", file=sys.stderr)
        return 1

    by_query: dict[str, list[str]] = {}
    feature_counts: dict[str, int] = {k: 0 for k in FEATURES}

    for qfile in qfiles:
        text = qfile.read_text(encoding="utf-8")
        found = []
        for name, pattern in FEATURES.items():
            if pattern.search(text):
                found.append(name)
                feature_counts[name] += 1
        by_query[qfile.name] = found

    print(f"{'query':40s} features")
    print("-" * 80)
    for name, feats in by_query.items():
        joined = ", ".join(feats) if feats else "(simple SELECT)"
        print(f"{name:40s} {joined}")

    print()
    print("feature coverage across all queries:")
    for name, count in feature_counts.items():
        status = "OK" if count > 0 else "MISSING"
        print(f"  {name:28s} {count:3d} queries   [{status}]")

    missing = [k for k, v in feature_counts.items() if v == 0]
    if missing:
        print(f"\n[!] Features not exercised in any query: {missing}")
        return 1
    print("\nAll enumerated features are exercised by at least one query.")
    return 0


if __name__ == "__main__":
    sys.exit(main())