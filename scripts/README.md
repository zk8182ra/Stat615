# Databricks Loader

Run `create_northstar_tables.py` in a Databricks Python notebook or job after uploading the module CSV files to a Unity Catalog Volume.

The script reads the CSV files from `/Volumes/<catalog>/<schema>/<volume>/`, validates their headers and row counts, writes Delta tables, and records the result in `northstar_table_load_audit`.

Before running it, set `CATALOG`, `SCHEMA`, and `VOLUME` at the top of the script.
