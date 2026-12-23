import duckdb
import os
from google.oauth2 import service_account
from google.auth.transport.requests import Request

# 1. Configuration
PROJECT_ID = "project-8b74ad74-a185-402d-933"
BUCKET = "multicloud-lakehouse-2026"
NAMESPACE = "multicloud_lakehouse_ingestion_lakehouse_source_s3"

# 2. Google Cloud authentication
credentials = service_account.Credentials.from_service_account_file(
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"],
    scopes=["https://www.googleapis.com/auth/cloud-platform"]
)

credentials.refresh(Request())

# 3. Initialize DuckDB
con = duckdb.connect()

con.execute("INSTALL iceberg")
con.execute("LOAD iceberg")

con.execute("INSTALL httpfs")
con.execute("LOAD httpfs")

# 4. Authenticate with the Iceberg catalog
con.execute(f"""
CREATE SECRET biglake_secret (
    TYPE ICEBERG,
    TOKEN '{credentials.token}',
    EXTRA_HTTP_HEADERS MAP {{
        'x-goog-user-project': '{PROJECT_ID}'
    }}
)
""")

# 5. Authenticate with GCS
con.execute(f"""
CREATE SECRET gcs_secret (
    TYPE GCS,
    BEARER_TOKEN '{credentials.token}',
    SCOPE 'gs://{BUCKET}/'
)
""")

# 6. Connect to the Iceberg REST catalog
con.execute(f"""
ATTACH 'gs://{BUCKET}'
AS lakehouse (
    TYPE ICEBERG,
    URI 'https://biglake.googleapis.com/iceberg/v1/restcatalog',
    SECRET biglake_secret,
    ACCESS_DELEGATION_MODE 'none'
)
""")

# 7. Discover available tables
con.sql("SHOW ALL TABLES").show()

# 8. Query customer records
con.sql(f"""
SELECT
    CAST(data::JSON->>'customer_id' AS INTEGER) AS customer_id,
    data::JSON->>'name' AS name,
    data::JSON->>'city' AS city
FROM lakehouse.{NAMESPACE}.customers
ORDER BY customer_id
""").show()

# 9. Verify customer count
con.sql(f"""
SELECT COUNT(*) AS total_customers
FROM lakehouse.{NAMESPACE}.customers
""").show()

con.close()