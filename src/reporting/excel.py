from pathlib import Path
import pandas as pd

from src.config import REPORTS_DIR


def _safe_sheet_name(raw_name: str, existing: set[str]) -> str:
    cleaned = "".join(ch for ch in raw_name if ch not in r"[]:*?/\\")[:31] or "Sheet"
    candidate = cleaned
    counter = 1
    while candidate in existing:
        suffix = f"_{counter}"
        candidate = f"{cleaned[: 31 - len(suffix)]}{suffix}"
        counter += 1
    existing.add(candidate)
    return candidate


def export_excel_report(
    query_results: dict[str, pd.DataFrame],
    anomalies_df: pd.DataFrame | None = None,
    output_path: Path = REPORTS_DIR / "olist_analytics.xlsx",
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    used_names: set[str] = set()

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        if anomalies_df is not None:
            sheet_name = _safe_sheet_name("anomalies_summary", used_names)
            anomalies_df.head(5000).to_excel(writer, sheet_name=sheet_name, index=False)

        for name, df in query_results.items():
            sheet_name = _safe_sheet_name(name, used_names)
            df.head(5000).to_excel(writer, sheet_name=sheet_name, index=False)

    return output_path