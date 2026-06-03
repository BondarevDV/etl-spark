#!/bin/bash
set -e

DB_HOST="${METASTORE_DB_HOST:-hive-metastore-db}"
DB_PORT="${METASTORE_DB_PORT:-5432}"

echo "==> Waiting for PostgreSQL at ${DB_HOST}:${DB_PORT}..."
until nc -z "${DB_HOST}" "${DB_PORT}"; do
  sleep 2
done

echo "==> Checking Hive schema..."
VALIDATE_OUTPUT=$(/opt/hive/bin/schematool -dbType postgres -validate 2>&1 || true)

if echo "$VALIDATE_OUTPUT" | grep -q "Done with metastore validation: VALID"; then
  echo "==> Schema is VALID. Skipping initSchema."
elif echo "$VALIDATE_OUTPUT" | grep -qiE "Schema version not stored|not exist|No such object|FAILED|Metastore schema version is not compatible"; then
  echo "==> Schema missing or incompatible. Running initSchema..."
  /opt/hive/bin/schematool -dbType postgres -initSchema
  echo "==> initSchema done."
else
  echo "$VALIDATE_OUTPUT"
  echo "==> Proceeding with startup."
fi

echo "==> Starting Hive Metastore..."
exec /opt/hive/bin/hive --service metastore
