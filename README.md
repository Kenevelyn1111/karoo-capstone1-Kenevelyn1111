# Karoo Agriculture Capstone: Q4 Performance Report

This repository contains the database schema, data loading scripts, and Python automation tools to generate the Q4 performance report for Karoo Organics' leadership team.

## Project Structure
- `schema.sql`: DDL statements defining the database structure.
- `load_data.py`: A Python script using `psycopg2` to ingest the baseline CSV data and insert additional required records.
- `analytics.sql`: Pure SQL file containing the analytical queries required by the prompt.
- `generate_q4_report.py`: A Python automation script that connects to the database, executes the queries, outputs results to a CSV file (`q4_performance.csv`), and prints a summary.
- `suppliers.csv`, `orders.csv`, `targets.csv`: Dummy baseline data used to populate the tables if you have not provided the real files yet.

## Design Choices

1. **Schema Design**:
   - Included `ON DELETE CASCADE` for foreign keys on the `Orders`, `Certifications`, and `Harvest_Log` tables pointing to `Suppliers` to maintain referential integrity.
   - Used appropriate constraints like `UNIQUE (supplier_id, certification_name)` to prevent duplicate active certifications for a supplier.
   - Enforced `NOT NULL` constraints strictly to prevent bad data ingestion.

2. **Python vs. SQL Data Loading**:
   - `load_data.py` uses `psycopg2.extras.execute_values` for efficient multi-row insertions.
   - Python was chosen over pure `SQL` for the data ingestion layer because it robustly handles reading local CSV files and parameterizing queries to avoid SQL injection syntax errors with raw data.

3. **Analytics**:
   - Used `COALESCE` to ensure regions with no orders still show up as $0 instead of `NULL`.
   - Used `RANK()` instead of `DENSE_RANK()` for the top 3 suppliers calculation, as standard ranking is generally preferred for simple leaderboards unless specific tie-handling rules apply.
   - Query calculations are modularized within `generate_q4_report.py` to decouple SQL text from Python logic.

## Usage
1. Set the appropriate environment variables for your PostgreSQL server: `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASS`.
2. Run `psql -f schema.sql` to generate the tables.
3. Run `python load_data.py` to ingest the CSVs and dummy rows.
4. Run `python generate_q4_report.py` to generate `q4_performance.csv`.
