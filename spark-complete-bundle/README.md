# Spark bundle: 3.5.4 and 4.1.2

This bundle contains two complete example stacks:
- Spark 3.5.4 + Hive Metastore + MinIO + Iceberg
- Spark 4.1.2 + Hive Metastore + MinIO + Iceberg

Each stack includes:
- docker-compose file
- Dockerfile for Spark image
- spark-defaults.conf
- hive-site.xml
- core-site.xml
- docker-entrypoint-hive.sh
- download instructions for offline jars and Spark tgz archives

## Prerequisites
- Docker and Docker Compose plugin
- Existing external Docker network `devops-network`

Create the network once:
```bash
docker network create devops-network
```

## Offline files to download

### Spark 3.5.4
- Spark archive: `spark-3.5.4-bin-hadoop3.tgz`
  - Official downloads page: https://spark.apache.org/downloads.html
  - Huawei mirror: https://repo.huaweicloud.com/apache/spark/spark-3.5.4/spark-3.5.4-bin-hadoop3.tgz
- JARs:
  - https://repo1.maven.org/maven2/org/apache/iceberg/iceberg-spark-runtime-3.5_2.12/1.5.2/iceberg-spark-runtime-3.5_2.12-1.5.2.jar
  - https://repo1.maven.org/maven2/org/apache/iceberg/iceberg-aws-bundle/1.5.2/iceberg-aws-bundle-1.5.2.jar
  - https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-aws/3.3.6/hadoop-aws-3.3.6.jar
  - https://repo1.maven.org/maven2/com/amazonaws/aws-java-sdk-bundle/1.12.262/aws-java-sdk-bundle-1.12.262.jar

### Spark 4.1.2
- Spark archive: `spark-4.1.2-bin-hadoop3.tgz`
  - Official downloads page: https://spark.apache.org/downloads.html
  - Apache download redirect pattern is used by official Docker image metadata for 4.1.2.
- JARs:
  - iceberg-spark-runtime-4.1_2.13-1.11.0.jar
  - iceberg-aws-bundle-1.11.0.jar
  - hadoop-aws-3.4.1.jar
  - aws-java-sdk-bundle-1.12.262.jar

Place these files into each stack's `jars/` directory and put the Spark tgz file next to the corresponding Dockerfile.

## Build and run Spark 3.5.4
```bash
cd spark-3.5.4
docker compose -f docker-compose.spark-hive-s3.yml build
docker compose -f docker-compose.spark-hive-s3.yml up -d
```

## Build and run Spark 4.1.2
```bash
cd spark-4.1.2
docker compose -f docker-compose.spark-hive-s3.yml build
docker compose -f docker-compose.spark-hive-s3.yml up -d
```

## Smoke checks
```bash
docker exec -it spark-master python --version
docker exec -it spark-master spark-submit --version
docker exec -it spark-master bash -lc 'ls /opt/spark/jars | grep iceberg'
```
