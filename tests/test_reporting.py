from pathlib import Path

import pandas as pd

from src.reporting.charts import generate_charts
from src.reporting.csv_export import export_csv_reports
from src.reporting.excel import export_excel_report
from src.reporting.pdf import build_pdf_report


def test_export_csv_reports_creates_files(tmp_path):
    query_results = {
        "test_query_1": pd.DataFrame({"a": [1, 2], "b": [3, 4]}),
        "test_query_2": pd.DataFrame({"x": [5]}),
    }
    anomalies = pd.DataFrame({
        "order_id": ["o1", "o2"],
        "anomaly_vote_count": [3, 0],
        "is_flagged": [True, False],
    })
    paths = export_csv_reports(query_results, anomalies, output_dir=tmp_path)

    assert len(paths) == 3
    for p in paths.values():
        assert Path(p).exists()
        assert Path(p).stat().st_size > 0


def test_export_excel_report_creates_workbook(tmp_path):
    query_results = {"q1": pd.DataFrame({"a": [1, 2, 3]})}
    anomalies = pd.DataFrame({"is_flagged": [True, False, False]})
    out = tmp_path / "test.xlsx"
    result = export_excel_report(query_results, anomalies, output_path=out)

    assert Path(result).exists()
    assert Path(result).stat().st_size > 1000


def test_generate_charts_creates_pngs(tmp_path):
    anomalies = pd.DataFrame({
        "overall_severity": ["low", "medium", "critical", "low"],
    })
    query_results = {
        "test_q": pd.DataFrame({"category": ["a", "b", "c"], "value": [10, 20, 30]})
    }
    paths = generate_charts(anomalies, query_results, output_dir=tmp_path)

    assert len(paths) >= 2
    for p in paths:
        assert Path(p).exists()
        assert Path(p).stat().st_size > 500


def test_build_pdf_report_creates_pdf(tmp_path):
    summary = ["Line 1", "Line 2", "Line 3"]
    out = tmp_path / "report.pdf"
    result = build_pdf_report(summary, chart_paths=[], output_path=out)

    assert Path(result).exists()
    assert Path(result).stat().st_size > 500