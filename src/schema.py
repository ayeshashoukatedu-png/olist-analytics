from pathlib import Path
import pandas as pd

from src.config import OLIST_TABLES, RAW_DATA_DIR


def _read_preserving_zeros(csv_path: Path) -> pd.DataFrame:
    """Read as strings; empty cells → NaN. Preserves leading zeros on zip prefixes."""
    return pd.read_csv(csv_path, dtype=str, keep_default_na=False, na_values=[""])


def profile_csv(csv_path: Path) -> dict:
    df = _read_preserving_zeros(csv_path)
    null_counts = df.isna().sum().to_dict()
    duplicate_rows = int(df.duplicated().sum())
    return {
        "file": csv_path.name,
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "column_names": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "null_counts": {k: int(v) for k, v in null_counts.items() if v > 0},
        "duplicate_rows": duplicate_rows,
    }


def profile_all_raw_csvs(raw_dir: Path = RAW_DATA_DIR) -> list[dict]:
    profiles: list[dict] = []
    for _, filename in OLIST_TABLES.items():
        path = raw_dir / filename
        if path.exists():
            profiles.append(profile_csv(path))
    return profiles