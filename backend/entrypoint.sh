#!/bin/sh
set -eu

echo "Running database migrations..."

RETRIES=5
until alembic upgrade head; do
  RETRIES=$((RETRIES - 1))
  if [ "$RETRIES" -eq 0 ]; then
    echo "ERROR: Migration failed after all retries."
    exit 1
  fi
  echo "Migration failed, retrying in 5s... ($RETRIES retries left)"
  sleep 5
done

echo "Starting application server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
