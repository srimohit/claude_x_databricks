<img src="assets/banner.svg" alt="Bookings, passengers and airports joined into one dashboard" width="100%">

# Flight bookings pipeline on Databricks

![Databricks](https://img.shields.io/badge/Databricks-FF3621?style=flat-square&logo=databricks&logoColor=white)
![PySpark](https://img.shields.io/badge/PySpark-E25A1C?style=flat-square&logo=apachespark&logoColor=white)
![Delta Lake](https://img.shields.io/badge/Delta%20Lake-00ADD4?style=flat-square)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude%20Code-D97757?style=flat-square&logo=claude&logoColor=white)

A small pipeline that loads flight booking CSVs into Delta tables, joins them, counts bookings per city and shows the result on a dashboard. It runs on serverless compute, so no cluster is needed.

## Pipeline

```mermaid
flowchart LR
    a[/airports.csv/] --> raw
    b[/bookings.csv/] --> raw
    p[/passengers.csv/] --> raw
    raw["raw<br/>3 Delta tables"] --> e["enriched<br/>bookings_enriched"]
    e --> c["curated<br/>bookings_per_city"]
    c --> d["Dashboard"]
    classDef key fill:#FF6B4A,stroke:#FF6B4A,color:#10182B,font-weight:bold
    classDef warn stroke:#FF6B4A,stroke-width:2px,stroke-dasharray:5 4
    class d key
```

The `load_raw_csvs` job runs three tasks in order:

| Task | Script | Output |
|---|---|---|
| `load_csvs` | `load_raw.py` | `claudecatalog.raw.airports`, `bookings` and `passengers` |
| `build_enriched` | `build_enriched.py` | `claudecatalog.enriched.bookings_enriched` |
| `build_curated` | `build_curated.py` | `claudecatalog.curated.bookings_per_city` (view) |

- **Load:** pandas reads each CSV from [anshlambagit/Claude_X_Dtabricks](https://github.com/anshlambagit/Claude_X_Dtabricks), pinned to one commit, and PySpark writes it as a Delta table.
- **Join:** `bookings` is left joined to `passengers` on `passenger_id` and to `airports` on `airport_id`. `booking_date` is converted from text to a date.
- **Count:** bookings are grouped by the city and country of the booking's airport.

Each run overwrites the tables.

## Requirements

- A Databricks workspace with serverless compute and access to `raw.githubusercontent.com`
- A Unity Catalog catalog named `claudecatalog`. The scripts create the schemas, but not the catalog.
- [Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/install), authenticated with a profile

## Deploy and run

The job is defined as a Databricks Asset Bundle in `databricks.yml` and `resources/`. Replace `<PROFILE>` with your CLI profile.

```bash
databricks bundle validate --profile <PROFILE>
databricks bundle deploy --profile <PROFILE>
databricks bundle run load_raw_csvs --profile <PROFILE>
```

If a `load_raw_csvs` job already exists in your workspace, bind it before the first deploy to avoid creating a second one:

```bash
databricks bundle deployment bind load_raw_csvs <JOB_ID> --profile <PROFILE>
```

## Dashboard

`bookings_per_city.lvdash.json` shows total bookings, the number of cities, the average per city, the top 10 cities and a table of all cities. The job does not create it. After the job has run once, create it with:

```bash
databricks lakeview create \
  --display-name "Bookings per City" \
  --warehouse-id <WAREHOUSE_ID> \
  --dataset-catalog claudecatalog \
  --dataset-schema curated \
  --serialized-dashboard "$(cat bookings_per_city.lvdash.json)" \
  --profile <PROFILE>
```

To change the dashboard, edit `build_dashboard_json.py` and run it to regenerate the JSON file.

## Running a script from your machine

The scripts also run locally through Databricks Connect, using the `DEFAULT` CLI profile. They need Python 3.12:

```bash
pip install -r requirements.txt
python load_raw.py
```
