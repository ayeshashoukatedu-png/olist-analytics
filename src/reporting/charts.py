from pathlib import Path

import matplotlib
matplotlib.use("Agg")   # headless backend; must be set before pyplot import
import matplotlib.pyplot as plt
import pandas as pd

from src.config import FIGURES_DIR


def generate_charts(
    anomalies_df: pd.DataFrame | None = None,
    query_results: dict[str, pd.DataFrame] | None = None,
    output_dir: Path = FIGURES_DIR,
    max_query_charts: int = 8,
) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    saved_charts: list[Path] = []

    if anomalies_df is not None and "overall_severity" in anomalies_df.columns:
        severity_counts = anomalies_df["overall_severity"].value_counts()
        fig, ax = plt.subplots(figsize=(7, 4))
        severity_counts.plot(kind="bar", ax=ax, color="#2b5c8f")
        ax.set_title("Order Anomaly Counts by Overall Severity")
        ax.set_xlabel("Severity")
        ax.set_ylabel("Order Count")
        plt.tight_layout()
        chart_path = output_dir / "anomaly_severity.png"
        fig.savefig(chart_path, dpi=150)
        plt.close(fig)
        saved_charts.append(chart_path)

    if query_results:
        made = 0
        for name, df in query_results.items():
            if made >= max_query_charts:
                break
            if len(df.columns) < 2 or df.empty:
                continue
            x_col, y_col = df.columns[0], df.columns[1]
            if not pd.api.types.is_numeric_dtype(df[y_col]):
                continue
            plot_df = df.head(15)
            fig, ax = plt.subplots(figsize=(8, 4.5))
            ax.bar(plot_df[x_col].astype(str), plot_df[y_col], color="#3b8ea5")
            ax.set_title(name.replace("_", " ").title())
            ax.set_xlabel(str(x_col))
            ax.set_ylabel(str(y_col))
            plt.xticks(rotation=35, ha="right")
            plt.tight_layout()
            out_file = output_dir / f"{name}.png"
            fig.savefig(out_file, dpi=150)
            plt.close(fig)
            saved_charts.append(out_file)
            made += 1

    return saved_charts