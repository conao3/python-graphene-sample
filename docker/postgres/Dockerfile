FROM postgres:17-alpine

COPY dvdrental.tar /tmp/dvdrental.tar
COPY --chmod=0755 restore_db.sh /docker-entrypoint-initdb.d/
