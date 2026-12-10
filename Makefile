.PHONY: lint test ingest report all clean

lint:
	ruff check src tests

test:
	pytest -q

ingest:
	python -c "from src.ingest import ingest_csvs; print(ingest_csvs())"

report:
	python run.py

all: lint test report

clean:
	rm -rf data/interim/* data/processed/* reports/csv/* reports/figures/* reports/*.xlsx reports/*.pdf data/olist.db