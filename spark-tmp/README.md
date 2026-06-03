# Data Platform Runtime Config

## Идея
- Hive Metastore стартует без S3
- MinIO нужен для Iceberg
- S3/Iceberg конфиг задаётся runtime-уровнем: Jupyter / Airflow / spark-submit

## Что в этом комплекте
- `spark-defaults.conf` содержит только базовые Spark-настройки
- Iceberg + S3A НЕ зашиты глобально в Spark
- `apps/test_iceberg_runtime.py` показывает правильный runtime-подход

## Перед запуском
```bash
docker network create devops-network || true
```

## Запуск платформы
```bash
docker compose -f docker-compose.spark.yml down -v
docker compose -f docker-compose.spark.yml up --build -d
```

## MinIO
Открыть:
- http://localhost:9001
- login: admin
- password: password123

Создать bucket вручную:
- `iceberg-bucket`

## Проверка Hive
```bash
docker logs -f hive-metastore
```

Ожидаемо:
- `==> initSchema done.` при первом запуске
- `Starting Hive Metastore Server`

## Проверка Spark + Iceberg через runtime config
```bash
docker exec -it spark-master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  /opt/spark/apps/test_iceberg_runtime.py
```

## Пример для Jupyter
```python
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("JupyterIceberg")
    .master("spark://spark-master:7077")
    .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
    .config("spark.sql.catalog.iceberg_catalog", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.iceberg_catalog.type", "hive")
    .config("spark.sql.catalog.iceberg_catalog.uri", "thrift://hive-metastore:9083")
    .config("spark.sql.catalog.iceberg_catalog.io-impl", "org.apache.iceberg.aws.s3.S3FileIO")
    .config("spark.sql.catalog.iceberg_catalog.warehouse", "s3a://iceberg-bucket/warehouse")
    .config("spark.sql.catalog.iceberg_catalog.s3.endpoint", "http://minio:9000")
    .config("spark.sql.catalog.iceberg_catalog.s3.path-style-access", "true")
    .config("spark.sql.defaultCatalog", "iceberg_catalog")
    .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000")
    .config("spark.hadoop.fs.s3a.access.key", "admin")
    .config("spark.hadoop.fs.s3a.secret.key", "password123")
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    .config("spark.hadoop.fs.s3a.aws.credentials.provider", "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider")
    .getOrCreate()
)
```

## Пример для Airflow SparkSubmitOperator
```python
SparkSubmitOperator(
    task_id="iceberg_job",
    conn_id="spark_default",
    application="/opt/spark/apps/job.py",
    conf={
        "spark.sql.extensions": "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions",
        "spark.sql.catalog.iceberg_catalog": "org.apache.iceberg.spark.SparkCatalog",
        "spark.sql.catalog.iceberg_catalog.type": "hive",
        "spark.sql.catalog.iceberg_catalog.uri": "thrift://hive-metastore:9083",
        "spark.sql.catalog.iceberg_catalog.io-impl": "org.apache.iceberg.aws.s3.S3FileIO",
        "spark.sql.catalog.iceberg_catalog.warehouse": "s3a://iceberg-bucket/warehouse",
        "spark.sql.catalog.iceberg_catalog.s3.endpoint": "http://minio:9000",
        "spark.sql.catalog.iceberg_catalog.s3.path-style-access": "true",
        "spark.sql.defaultCatalog": "iceberg_catalog",
        "spark.hadoop.fs.s3a.endpoint": "http://minio:9000",
        "spark.hadoop.fs.s3a.access.key": "admin",
        "spark.hadoop.fs.s3a.secret.key": "password123",
        "spark.hadoop.fs.s3a.path.style.access": "true",
        "spark.hadoop.fs.s3a.impl": "org.apache.hadoop.fs.s3a.S3AFileSystem",
        "spark.hadoop.fs.s3a.aws.credentials.provider": "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider",
        "spark.hadoop.fs.s3a.connection.ssl.enabled": "false",
    }
)
```
