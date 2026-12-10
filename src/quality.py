import pandas as pd


def audit_dataframe(df: pd.DataFrame, table_name: str, pk_cols: list[str] | None = None) -> dict:
    report: dict = {
        "table": table_name,
        "row_count": int(len(df)),
        "null_by_column": {col: int(cnt) for col, cnt in df.isna().sum().items() if cnt > 0},
        "exact_duplicate_rows": int(df.duplicated().sum()),
    }

    if pk_cols and all(c in df.columns for c in pk_cols):
        dup_pk = int(df.duplicated(subset=pk_cols).sum())
        null_pk = int(df[pk_cols].isna().any(axis=1).sum())
        report["duplicate_pk_rows"] = dup_pk
        report["null_pk_rows"] = null_pk
    else:
        report["duplicate_pk_rows"] = None
        report["null_pk_rows"] = None

    return report


def check_numeric_bounds(
    df: pd.DataFrame,
    column: str,
    min_allowed: float | None = None,
    max_allowed: float | None = None,
) -> dict:
    if column not in df.columns:
        return {"column": column, "present": False, "out_of_bounds_count": 0}

    series = pd.to_numeric(df[column], errors="coerce")
    mask = pd.Series(False, index=df.index)
    if min_allowed is not None:
        mask = mask | (series < min_allowed)
    if max_allowed is not None:
        mask = mask | (series > max_allowed)

    flagged_indices = df.index[mask].tolist()
    return {
        "column": column,
        "present": True,
        "min_allowed": min_allowed,
        "max_allowed": max_allowed,
        "out_of_bounds_count": int(len(flagged_indices)),
        "flagged_row_indices": flagged_indices[:50],
    }


def check_timestamp_order(
    df: pd.DataFrame,
    earlier_col: str,
    later_col: str,
) -> dict:
    if earlier_col not in df.columns or later_col not in df.columns:
        return {"present": False, "inverted_count": 0}

    t1 = pd.to_datetime(df[earlier_col], errors="coerce")
    t2 = pd.to_datetime(df[later_col], errors="coerce")
    valid = t1.notna() & t2.notna()
    inverted_mask = valid & (t2 < t1)
    return {
        "present": True,
        "earlier_col": earlier_col,
        "later_col": later_col,
        "inverted_count": int(inverted_mask.sum()),
        "flagged_row_indices": df.index[inverted_mask].tolist()[:50],
    }