"""Load the airports, bookings and passengers CSVs from GitHub into claudecatalog.raw."""

import os

import pandas as pd
from databricks.connect import DatabricksSession

BASE_URL = (
    "https://raw.githubusercontent.com/anshlambagit/Claude_X_Dtabricks/"
    "b4cc0eca24e327cbf70346c553587095f9894bf1"
)
TABLES = ["airports", "bookings", "passengers"]
SCHEMA = "claudecatalog.raw"

# Inside a job the session is already configured; locally, use the DEFAULT profile
builder = DatabricksSession.builder
if "DATABRICKS_RUNTIME_VERSION" not in os.environ:
    builder = builder.profile("DEFAULT").serverless(True)
spark = builder.getOrCreate()

for name in TABLES:
    # pandas reads straight from GitHub
    pdf = pd.read_csv(f"{BASE_URL}/{name}.csv")

    # PySpark handles everything after the fetch
    table = f"{SCHEMA}.{name}"
    spark.createDataFrame(pdf).write.format("delta").mode("overwrite").saveAsTable(table)

    written = spark.table(table)
    print(f"{table}: {len(pdf)} rows in CSV, {written.count()} rows in table")
    written.printSchema()
    written.show(3, truncate=False)
