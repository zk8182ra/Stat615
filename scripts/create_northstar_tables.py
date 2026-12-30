"""Create Delta tables from Northstar Holdings LLC module CSV files.

Run this script in a Databricks Python notebook or Databricks job after the
CSV files have been uploaded to a Unity Catalog Volume. Update CATALOG,
SCHEMA, and VOLUME below to match your environment.

The script creates one managed Delta table per module. It is safe to rerun
when WRITE_MODE is "overwrite". Set WRITE_MODE to "errorifexists" if you
want the job to stop rather than replace an existing table.
"""

from __future__ import annotations

from datetime import datetime, timezone

from pyspark.sql import SparkSession
from pyspark.sql.functions import current_timestamp


# Configure these three values before running in Databricks.
CATALOG = "main"
SCHEMA = "northstar_training"
VOLUME = "course_data"
WRITE_MODE = "overwrite"  # Valid options: overwrite, errorifexists, ignore
MAX_EXPECTED_ROWS = 100_000


DATASETS = [
    "module_01_company_overview_events.csv",
    "module_02_customer_master.csv",
    "module_03_business_kpis.csv",
    "module_04_order_data_quality.csv",
    "module_05_marketing_engagement.csv",
    "module_06_sales_forecast_history.csv",
    "module_07_operations_fulfillment.csv",
    "module_08_finance_review_queue.csv",
    "module_09_validation_holdout.csv",
    "module_10_customer_segmentation.csv",
    "module_11_sales_it_patterns.csv",
    "module_12_ai_knowledge_articles.csv",
    "module_13_cloud_fact_orders.csv",
    "module_14_governance_cases.csv",
    "module_15_executive_decisions.csv",
    "module_16_consulting_studio.csv",
    "module_17_executive_briefings.csv",
    "module_18_senior_consultant_capstone.csv",
]


def quote_identifier(name: str) -> str:
    """Quote a Unity Catalog identifier defensively."""
    return f"`{name.replace('`', '``')}`"


def source_path(filename: str) -> str:
    return f"/Volumes/{CATALOG}/{SCHEMA}/{VOLUME}/{filename}"


def table_name(filename: str) -> str:
    return filename.removesuffix(".csv")


def qualified_table(filename: str) -> str:
    return ".".join(
        [quote_identifier(CATALOG), quote_identifier(SCHEMA), quote_identifier(table_name(filename))]
    )


def read_csv(spark: SparkSession, path: str):
    """Load a typed CSV and fail immediately on malformed records."""
    return (
        spark.read.format("csv")
        .option("header", "true")
        .option("inferSchema", "true")
        .option("mode", "FAILFAST")
        .option("multiLine", "false")
        .load(path)
    )


def validate_frame(dataframe, filename: str) -> int:
    """Reject empty or unexpectedly large files before writing a table."""
    if not dataframe.columns:
        raise ValueError(f"{filename} has no header columns.")
    if len(dataframe.columns) != len(set(dataframe.columns)):
        raise ValueError(f"{filename} has duplicate header columns: {dataframe.columns}")

    rows = dataframe.count()
    if rows == 0:
        raise ValueError(f"{filename} has no data records.")
    if rows > MAX_EXPECTED_ROWS:
        raise ValueError(
            f"{filename} has {rows:,} records, exceeding the configured limit of "
            f"{MAX_EXPECTED_ROWS:,}."
        )
    return rows


def main() -> None:
    if WRITE_MODE not in {"overwrite", "errorifexists", "ignore"}:
        raise ValueError("WRITE_MODE must be overwrite, errorifexists, or ignore.")

    spark = SparkSession.getActiveSession() or SparkSession.builder.getOrCreate()
    spark.sql(
        f"CREATE SCHEMA IF NOT EXISTS {quote_identifier(CATALOG)}.{quote_identifier(SCHEMA)}"
    )

    audit_rows = []
    for filename in DATASETS:
        path = source_path(filename)
        destination = qualified_table(filename)
        dataframe = read_csv(spark, path)
        expected_rows = validate_frame(dataframe, filename)

        writer = dataframe.write.format("delta").mode(WRITE_MODE)
        if WRITE_MODE == "overwrite":
            writer = writer.option("overwriteSchema", "true")
        writer.saveAsTable(destination)

        actual_rows = spark.table(destination).count()
        if actual_rows != expected_rows:
            raise RuntimeError(
                f"Row-count mismatch for {destination}: source={expected_rows:,}, "
                f"table={actual_rows:,}."
            )

        audit_rows.append((filename, destination.replace("`", ""), actual_rows, len(dataframe.columns)))
        print(
            f"Created {destination} from {path}: {actual_rows:,} rows, "
            f"{len(dataframe.columns)} columns"
        )

    audit_schema = "source_file STRING, table_name STRING, row_count LONG, column_count INT"
    audit_df = spark.createDataFrame(audit_rows, audit_schema).withColumn(
        "loaded_at_utc", current_timestamp()
    )
    audit_table = ".".join(
        [quote_identifier(CATALOG), quote_identifier(SCHEMA), quote_identifier("northstar_table_load_audit")]
    )
    audit_df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(audit_table)

    print(f"Completed {len(DATASETS)} table loads at {datetime.now(timezone.utc).isoformat()}")
    print(f"Load audit table: {audit_table}")


if __name__ == "__main__":
    main()
