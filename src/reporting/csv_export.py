from pathlib import Path
import pandas as pd

from src.config import CSV_REPORTS_DIR


def export_csv_reports(
    query_results: dict[str, pd.DataFrame],
    anomalies_df: pd.DataFrame | None = None,
    output_dir: Path = CSV_REPORTS_DIR,
) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    exported: dict[str, Path] = {}

    for name, df in query_results.items():
        path = output_dir / f"{name}.csv"
        df.to_csv(path, index=False)
        exported[name] = path

    if anomalies_df is not None:
        if "is_flagged" in anomalies_df.columns:
            flagged = anomalies_df[anomalies_df["is_flagged"]]
        elif "anomaly_vote_count" in anomalies_df.columns:
            # Fallback for callers that haven't yet been migrated to is_flagged.
            flagged = anomalies_df[anomalies_df["anomaly_vote_count"] > 0]
        else:
            flagged = anomalies_df
        anom_path = output_dir / "flagged_anomalies.csv"
        flagged.to_csv(anom_path, index=False)
        exported["flagged_anomalies"] = anom_path

    return exported