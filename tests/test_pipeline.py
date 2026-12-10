from pathlib import Path

from src.pipeline import run_all


def test_full_pipeline_on_tiny_fixtures(tiny_raw_dir, empty_db, tmp_path):
    interim = tmp_path / "interim"
    processed = tmp_path / "processed"
    reports = tmp_path / "reports"

    summary = run_all(
        raw_dir=tiny_raw_dir,
        db_path=empty_db,
        interim_dir=interim,
        processed_dir=processed,
        reports_dir=reports,
    )

    assert len(summary["inserted_counts"]) == 9
    assert summary["inserted_counts"]["customers"] == 3
    assert summary["query_count"] >= 1
    assert summary["orders_analyzed"] == 3
    assert "is_flagged" not in summary  # sanity: not exposed at top level

    assert Path(summary["excel_report"]).exists()
    assert Path(summary["pdf_report"]).exists()
    assert (reports / "csv").exists()
    assert (interim / "orders_clean.csv").exists()
    assert (processed / "anomalies.csv").exists()