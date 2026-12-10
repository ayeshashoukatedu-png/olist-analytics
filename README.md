# Olist Multi-Table E-Commerce Analytics & Anomaly Detector

End-to-end analytics and anomaly detection over the nine-table
[Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).
Loads 1.55M rows into SQLite, runs 16 analytics queries, five independent
anomaly detectors, and produces a full CSV / Excel / PDF report — from one
command.

## Quick start

```bash
git clone <this-repo>
cd olist-analytics
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

# Download the 9 CSVs from Kaggle into data/raw/  (gitignored, never committed)
#   olist_customers_dataset.csv
#   olist_geolocation_dataset.csv
#   olist_order_items_dataset.csv
#   olist_order_payments_dataset.csv
#   olist_order_reviews_dataset.csv
#   olist_orders_dataset.csv
#   olist_products_dataset.csv
#   olist_sellers_dataset.csv
#   product_category_name_translation.csv

python run.py