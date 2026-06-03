from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("IcebergRuntimeSmokeTestV2")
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

spark.sql("""
CREATE TABLE IF NOT EXISTS iceberg_catalog.default.events_v2 (
  event_id BIGINT,
  event_name STRING
) USING iceberg
""")

spark.sql("INSERT INTO iceberg_catalog.default.events_v2 VALUES (1, 'ok')")
spark.sql("SELECT * FROM iceberg_catalog.default.events_v2 ORDER BY event_id").show(truncate=False)

spark.stop()