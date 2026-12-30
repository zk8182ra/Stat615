# STAT 615 Data Mining for Analytics

This repository supports St. Cloud State University's STAT 615 Data Mining for Analytics course. Students progress through a fictional omnichannel retailer, Northstar Holdings LLC, from entry-level analyst work to an individual Senior Consultant Capstone.

## Course materials

- `docs/` contains the student course guide, including the detailed schedule, learning outcomes, policies, capstone pathway, and assignment calendar.
- `modules/` contains the 15 required live-session plan, spring-break/final-week schedule, and assignment due dates.
- `datasets/` contains 18 synthetic, UTF-8 CSV files and a manifest. Each file has 30,000 to 95,000 records and can be imported to a Databricks Volume.
- `scripts/create_northstar_tables.py` creates Delta tables from the CSV files after upload to a Unity Catalog Volume.
- `scripts/generate_northstar_datasets.py` deterministically rebuilds all synthetic datasets.

## Course calendar

Required live meetings are Wednesdays from January 13 through April 28, 2027, 5:30 PM to 8:20 PM Central Time. There is no class on March 3 for spring break. May 5 has no required meeting; the instructor is available for final capstone questions.

## Databricks quick start

1. Upload the contents of `datasets/` to a Unity Catalog Volume.
2. Edit `CATALOG`, `SCHEMA`, and `VOLUME` in `scripts/create_northstar_tables.py`.
3. Run the script in a Databricks notebook or job.

The loader validates the file schema and row count, writes one Delta table per module dataset, and creates `northstar_table_load_audit`.

## Data notice

All datasets are synthetic instructional data. They do not represent real customers, employees, vendors, transactions, or company operations.
