#!/bin/sh
set -eu

exec pg_restore --no-password --single-transaction --exit-on-error \
  --no-owner --no-privileges \
  --username="${POSTGRES_USER:?missing POSTGRES_USER}" \
  --dbname="${POSTGRES_DB:?missing POSTGRES_DB}" \
  /tmp/dvdrental.tar
