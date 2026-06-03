from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("CreateNamespaceSmokeTestV2")
    .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
    .config("spark.sql.catalog.iceberg_catalog", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.iceberg_catalog.type", "hive")
    .config("spark.sql.catalog.iceberg_catalog.uri", "thrift://hive-metastore:9083")
    # Локальный warehouse, чтобы Hive смог создать database
    .config("spark.sql.catalog.iceberg_catalog.warehouse", "/user/hive/warehouse")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

spark.sql("""
CREATE NAMESPACE IF NOT EXISTS iceberg_catalog.smoke_test
LOCATION '/user/hive/warehouse/smoke_test.db'
""")

print("Namespaces after create:")
spark.sql("SHOW NAMESPACES").show(truncate=False)
spark.sql("SHOW NAMESPACES LIKE 'smoke_test'").show(truncate=False)

spark.stop()