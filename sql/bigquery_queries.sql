-- 1. View raw customer records
SELECT *
FROM `project-8b74ad74-a185-402d-933`.`multicloud-lakehouse-2026`.`multicloud_lakehouse_ingestion_lakehouse_source_s3`.`customers`;


-- 2. Extract customer information from JSON
SELECT
    CAST(JSON_VALUE(data, '$.customer_id') AS INT64) AS customer_id,
    JSON_VALUE(data, '$.name') AS name,
    JSON_VALUE(data, '$.city') AS city
FROM `project-8b74ad74-a185-402d-933`.`multicloud-lakehouse-2026`.`multicloud_lakehouse_ingestion_lakehouse_source_s3`.`customers`
ORDER BY customer_id;


-- 3. Verify customer count
-- Initial ingestion: 8
-- After incremental ingestion: 12

SELECT COUNT(*) AS total_customers
FROM `project-8b74ad74-a185-402d-933`.`multicloud-lakehouse-2026`.`multicloud_lakehouse_ingestion_lakehouse_source_s3`.`customers`;


-- 4. View order records
SELECT *
FROM `project-8b74ad74-a185-402d-933`.`multicloud-lakehouse-2026`.`multicloud_lakehouse_ingestion_lakehouse_source_s3`.`orders`;