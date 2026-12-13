"""Create the curated view of bookings per city on top of the silver table."""

import os

from databricks.connect import DatabricksSession

# Inside a job the session is already configured; locally, use the DEFAULT profile
builder = DatabricksSession.builder
if "DATABRICKS_RUNTIME_VERSION" not in os.environ:
    builder = builder.profile("DEFAULT").serverless(True)
spark = builder.getOrCreate()

SOURCE = "claudecatalog.enriched.bookings_enriched"
VIEW = "claudecatalog.curated.bookings_per_city"

spark.sql("CREATE SCHEMA IF NOT EXISTS claudecatalog.curated")

# Country is part of the grouping so same-named cities in different countries stay separate
spark.sql(f"""
    CREATE OR REPLACE VIEW {VIEW} AS
    SELECT city, country, COUNT(*) AS booking_count
    FROM {SOURCE}
    GROUP BY city, country
""")

view = spark.table(VIEW)
total = view.agg({"booking_count": "sum"}).first()[0]
print(f"{VIEW}: {view.count()} cities, {total} bookings counted, {spark.table(SOURCE).count()} in source")
