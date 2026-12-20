# E-commerce Analytics on Microsoft Fabric

An end-to-end analytics project on Microsoft Fabric using a Medallion architecture (Bronze, Silver, Gold). It ingests simulated e-commerce data with planted data-quality issues, cleans and reconciles it, models it as a star schema, and reports on it in Power BI.

> All data is simulated. This is a learning project.

![Architecture](docs/architecture_fabric.png)

## Tech Stack
Microsoft Fabric (OneLake, Lakehouse, Warehouse) | PySpark | T-SQL | DAX | Power BI | Python | GitHub

## Pipeline
1. **Source:** `data_generator/generate_ecommerce.py` creates 5 tables (customers, products, orders, order_items, payments) with deliberate errors.
2. **Bronze (Lakehouse):** raw CSVs loaded as Delta tables with load metadata (`_ingested_at`, `_source_file`).
3. **Silver (Lakehouse, PySpark):**
   - removes duplicate orders and fills missing shipping cities
   - moves invalid line items to a quarantine table with a reject reason
   - reconciles each payment against the sum of its order items
   - logs every check to `dq_results`
4. **Gold (Warehouse, T-SQL):** star schema with `fact_order_items`, `dim_customer`, `dim_product`, `dim_date`.
5. **Semantic model:** relationships and DAX measures (Net Sales, Orders, Avg Order Value, Net Profit, Profit Margin %, Return Rate %).
6. **Report:** Sales Overview page in Power BI.

## Data Quality Results
| Check | Rows failed |
|---|---|
| Duplicate order_id | 800 of 80,800 |
| Missing shipping_city | 1,201 |
| Quantity <= 0 | 699 |
| Unit price <= 0 | 415 |
| Product not in products | 277 |
| Payment differs from sum of items | 1,616 (1,380 explained by quarantined items, 236 real differences) |

Failures are intentional: the errors were planted in the simulated data to demonstrate detection and reconciliation.

## Screenshots
![Sales report](docs/report_sales.png)
![Data model](docs/model_view.png)
![Data-quality results](docs/dq_results.png)

## Repository Structure
```
data_generator/   Python script that generates the simulated data
notebooks/        Fabric notebooks (Bronze, Silver)
sql/              Warehouse scripts (Gold layer), run in order
dax/              Semantic model measures
docs/             Architecture diagram and screenshots
```

## How to Reproduce
1. Run `data_generator/generate_ecommerce.py` (for example in Google Colab) to create the CSV files.
2. Create a Fabric workspace and a Lakehouse named `lh_ecommerce`, then upload the CSVs to `Files/raw`.
3. Run the notebooks in `notebooks/` in order (Bronze, then Silver).
4. Create a Warehouse named `wh_ecommerce`, add the Lakehouse to it, and run the scripts in `sql/` in order.
5. Create a semantic model, add relationships on the surrogate keys, and add the measures from `dax/measures.md`.

## Lessons Learned
- Quarantine invalid rows instead of deleting them silently.
- A reconciliation check should explain its differences (a payment mismatch can come from rows removed during cleaning).
- Direct Lake relationships require matching data types, so relate surrogate keys to surrogate keys.
- Measures that depend on other measures must be created after them.
- The Fabric Warehouse does not support `nvarchar`, so cast text functions to `VARCHAR`.

## Next Steps
- Add a Data Quality report page
- Schedule the load with a Fabric Data Pipeline
- Add Git integration and CI checks
- Add a real-time feed with Eventstream
