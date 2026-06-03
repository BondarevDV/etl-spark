from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("IcebergRuntimeSmokeTestV3")
    .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
    .config("spark.sql.catalog.iceberg_catalog", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.iceberg_catalog.type", "hive")
    .config("spark.sql.catalog.iceberg_catalog.uri", "thrift://hive-metastore:9083")
    .config("spark.sql.catalog.iceberg_catalog.io-impl", "org.apache.iceberg.aws.s3.S3FileIO")
    .config("spark.sql.catalog.iceberg_catalog.warehouse", "s3://iceberg-bucket/warehouse")
    .config("spark.sql.catalog.iceberg_catalog.s3.endpoint", "http://minio:9000")
    .config("spark.sql.catalog.iceberg_catalog.s3.path-style-access", "true")
    .config("spark.sql.catalog.iceberg_catalog.s3.region", "us-east-1")
    .config("spark.sql.catalog.iceberg_catalog.s3.access-key-id", "admin")
    .config("spark.sql.catalog.iceberg_catalog.s3.secret-access-key", "password123")
    .config("spark.sql.defaultCatalog", "iceberg_catalog")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

table_name = "iceberg_catalog.smoke_test.events_v3"
table_location = "s3://iceberg-bucket/warehouse/smoke_test.db/events_v3"

print("Current catalog:", spark.catalog.currentCatalog())
print("Warehouse conf:", spark.conf.get("spark.sql.catalog.iceberg_catalog.warehouse"))

print("Namespaces:")
spark.sql("SHOW NAMESPACES").show(truncate=False)

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {table_name} (
  event_id BIGINT,
  event_name STRING
)
USING iceberg
LOCATION '{table_location}'
""")

spark.sql(f"DELETE FROM {table_name}")
spark.sql(f"INSERT INTO {table_name} VALUES (1, 'ok')")

print(f"Data from {table_name}:")
spark.sql(f"SELECT * FROM {table_name} ORDER BY event_id").show(truncate=False)

spark.stop()