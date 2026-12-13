"""Join the raw bookings, passengers and airports tables into one silver table."""

import os

from databricks.connect import DatabricksSession
from pyspark.sql import functions as F

# Inside a job the session is already configured; locally, use the DEFAULT profile
builder = DatabricksSession.builder
if "DATABRICKS_RUNTIME_VERSION" not in os.environ:
    builder = builder.profile("DEFAULT").serverless(True)
spark = builder.getOrCreate()

RAW = "claudecatalog.raw"
TARGET = "claudecatalog.enriched.bookings_enriched"

bookings = spark.table(f"{RAW}.bookings")
passengers = spark.table(f"{RAW}.passengers")
airports = spark.table(f"{RAW}.airports")

# Left joins keep every booking, even one with no matching passenger or airport
enriched = (
    bookings.join(passengers, on="passenger_id", how="left")
    .join(airports, on="airport_id", how="left")
    .select(
        "booking_id",
        F.to_date("booking_date").alias("booking_date"),
        "amount",
        "flight_id",
        "passenger_id",
        F.col("name").alias("passenger_name"),
        "gender",
        "nationality",
        "airport_id",
        "airport_name",
        "city",
        "country",
    )
)

spark.sql("CREATE SCHEMA IF NOT EXISTS claudecatalog.enriched")
enriched.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(TARGET)

written = spark.table(TARGET)
checks = written.agg(
    F.count("*").alias("rows"),
    F.countDistinct("booking_id").alias("distinct_bookings"),
    F.count_if(F.col("passenger_name").isNull()).alias("no_passenger"),
    F.count_if(F.col("airport_name").isNull()).alias("no_airport"),
    F.count_if(F.col("booking_date").isNull()).alias("no_date"),
).first()
print(f"{TARGET}: bookings in raw = {bookings.count()}, {checks.asDict()}")
