# Multicloud Iceberg Lakehouse

## Overview

An end-to-end lakehouse implementation demonstrating incremental data ingestion, open table formats, separation of storage and compute, and cross-engine interoperability.

The project uses SeaweedFS as a local S3-compatible source instead of AWS S3, OLake as the ingestion engine, Apache Iceberg as the table format, and Google Cloud Storage as the destination storage layer.

BigQuery and DuckDB independently query the same Iceberg tables without maintaining separate copies of the data.

## Technologies Used

| Technology | Purpose |
|---|---|
| SeaweedFS | S3-compatible source storage |
| Docker | Local container infrastructure |
| OLake | Initial and incremental ingestion |
| Apache Iceberg | Open table format |
| Apache Parquet | Columnar data file format |
| Google Cloud Storage | Lakehouse storage |
| BigLake REST Catalog | Iceberg table catalog |
| BigQuery | Cloud query engine |
| DuckDB | Local query engine |
| Python | Authentication and query execution |

## Architecture

```text
SeaweedFS (S3-compatible storage)
             |
             | S3 API
             v
           OLake
             |
             | Iceberg writes
             v
    Google Cloud Lakehouse
    ┌─────────────────────┐
    │ BigLake REST Catalog│
    │ Apache Iceberg      │
    │ GCS / Parquet       │
    └─────────────────────┘
          /         \
         /           \
    BigQuery        DuckDB
```

## How the Components Connect

### 1. SeaweedFS to OLake

OLake connects to SeaweedFS through its S3-compatible API using a custom endpoint.

### 2. OLake to Apache Iceberg

OLake reads CSV files from the source and writes data into Apache Iceberg tables using Parquet files.

### 3. OLake to BigLake and GCS

The BigLake REST catalog manages table registration and metadata operations. Google Cloud Storage stores the physical data and Iceberg metadata files.

### 4. BigQuery to Iceberg

BigQuery queries the Iceberg tables through the native Lakehouse catalog integration.

### 5. DuckDB to Iceberg

DuckDB uses its Iceberg and HTTPFS extensions to connect to the REST catalog and access the underlying GCS files.

Google Cloud authentication is performed using temporary OAuth access tokens generated through a service account.

## Incremental Ingestion

The ingestion job uses:

- Full Refresh + Incremental sync
- File modification time as the cursor
- Append write mode

The initial ingestion loaded eight customer records. A second CSV file containing four additional customers was uploaded and ingested incrementally.

## Results

| Experiment | Result |
|---|---|
| Initial customer ingestion | 8 records |
| Incremental ingestion | 4 additional records |
| Final BigQuery customer count | 12 |
| Final DuckDB customer count | 12 |
| Cross-engine interoperability | Successful |

Both query engines successfully accessed the same underlying Iceberg table.

## Project Structure

```text
multicloud-lakehouse/
├── duckdb/
│   ├── duckdb_query.py
│   └── requirements.txt
├── olake/
│   └── docker-compose-v1.yml
├── sample_data/
│   ├── customers_001.csv
│   ├── customers_002.csv
│   └── orders_001.csv
├── sql/
│   └── bigquery_queries.sql
├── .gitignore
└── README.md
```

## Running the DuckDB Script

Install the Python dependencies:

```powershell
pip install -r duckdb/requirements.txt
```

Configure the service account credential path:

```powershell
$env:GOOGLE_APPLICATION_CREDENTIALS = "path/to/service-account.json"
```

Update the project ID, bucket and namespace in the Python script to match your Google Cloud environment.

Execute:

```powershell
python duckdb/duckdb_query.py
```

A configured BigLake REST catalog, GCS bucket, populated Iceberg tables and appropriate IAM permissions are required.

## Security

- Service account credentials are excluded from version control.
- Temporary OAuth tokens are generated at runtime.
- SeaweedFS is used as a local development source.
- Cloud storage access is controlled through Google Cloud IAM.

## Limitations

This project demonstrates a development-scale lakehouse architecture rather than a production deployment.

Append-based incremental ingestion can introduce duplicate records when existing source files are modified. Production implementations require additional deduplication, monitoring and security controls.

## Key Learnings

- S3-compatible object storage
- Initial and incremental ingestion
- Apache Iceberg architecture
- REST catalog integration
- Cloud authentication and IAM
- Separation of storage and compute
- Cross-engine interoperability
- Docker networking

## Conclusion

This project demonstrates how open table formats allow independent query engines to access a shared storage layer, reducing dependence on a single analytics engine.