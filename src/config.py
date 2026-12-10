from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
INTERIM_DATA_DIR = DATA_DIR / "interim"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
DB_PATH = DATA_DIR / "olist.db"

SQL_DIR = BASE_DIR / "sql"
SCHEMA_PATH = SQL_DIR / "schema.sql"
INDEXES_PATH = SQL_DIR / "indexes.sql"
QUERIES_DIR = SQL_DIR / "queries"

REPORTS_DIR = BASE_DIR / "reports"
CSV_REPORTS_DIR = REPORTS_DIR / "csv"
FIGURES_DIR = REPORTS_DIR / "figures"

# ORDER MATTERS: this is also the FK-safe insertion order.
# Parents first, children after. Do not reorder casually — see src/ingest.py.
OLIST_TABLES: dict[str, str] = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "product_category_translation": "product_category_name_translation.csv",   # was "category_translation"
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
}