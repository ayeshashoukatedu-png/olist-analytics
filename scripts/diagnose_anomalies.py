"""One-off: inspect anomaly detection output distribution."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

path = Path("data/processed/anomalies.csv")
if not path.exists():
    print(f"[!] {path} not found. Run `python run.py` first.", file=sys.stderr)
    sys.exit(1)

df = pd.read_csv(path)
n = len(df)
print(f"total rows: {n}")
print(f"columns: {list(df.columns)}\n")

if "is_flagged" in df.columns:
    flagged = int(df["is_flagged"].sum())
    print(f"is_flagged: {flagged} ({flagged / n * 100:.2f}%)\n")
else:
    print("[!] is_flagged column missing — pipeline.py / runner.py not updated\n")

if "anomaly_vote_count" in df.columns:
    print("vote distribution:")
    print(df["anomaly_vote_count"].value_counts().sort_index().to_string())
    print()

if "overall_severity" in df.columns:
    print("severity distribution (all rows):")
    print(df["overall_severity"].value_counts().to_string())
    print()
    if "is_flagged" in df.columns:
        print("severity distribution (is_flagged rows only):")
        print(df.loc[df["is_flagged"], "overall_severity"].value_counts().to_string())