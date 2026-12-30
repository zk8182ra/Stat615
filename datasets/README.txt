NORTHSTAR HOLDINGS LLC MODULE DATASETS

These CSV files are synthetic instructional data for the Data Mining course. All files are UTF-8, comma-delimited, include a header row, and contain fewer than 100,000 data records. They are designed for upload to a Databricks Volume and use the same fictional company story across all modules.

IMPORT PATTERN
1. Upload this folder or the individual CSV files to your Databricks Volume.
2. Read an individual file with Spark, for example:
   df = spark.read.option("header", True).option("inferSchema", True).csv("/Volumes/<catalog>/<schema>/<volume>/module_06_sales_forecast_history.csv")
3. Check inferred types, missing values, row count, and the data dictionary before modeling.

DATA HANDLING
- The files are synthetic. Do not present any record as a real person, order, system event, or business result.
- Treat label fields as instructional targets only. Explain what information would be available at the decision point before using a label in a real workflow.
- Do not use customer identifiers for sensitive decisions. The customer fields support learning about grain, joining, segmentation, and governance.
- See 00_dataset_manifest.csv for the module, business use case, and primary methods for each file.

FILE NAMING
module_01 through module_18 correspond to the course modules. The capstone file is an integrated, cross-functional dataset for the final individual Senior Consultant Capstone.
