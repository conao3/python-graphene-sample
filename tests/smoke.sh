#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
work=$(mktemp -d .smoke.XXXXXXXX)
source="graphene-source-${work##*.}"
target="graphene-target-${work##*.}"
image="graphene-smoke:$(printf '%s' "${work##*.}" | tr '[:upper:]' '[:lower:]')"
cleanup() {
  docker rm -fv "$source" "$target" >/dev/null 2>&1 || :
  docker image rm "$image" >/dev/null 2>&1 || :
  rm -rf "$work"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

start_db() {
  docker run -d --network=none --tmpfs /var/lib/postgresql/data --name "$1" \
    -e POSTGRES_USER=fixture_reader -e POSTGRES_DB=fixture_db \
    -e POSTGRES_PASSWORD=ci-only-password "$2" >/dev/null
  attempts=0
  # The stock entrypoint's temporary server is Unix-socket-only.
  until docker exec "$1" pg_isready -q -h 127.0.0.1 -U fixture_reader -d fixture_db; do
    attempts=$((attempts + 1))
    if [ "$attempts" -ge 45 ]; then
      docker logs "$1" >&2
      return 1
    fi
    sleep 1
  done
}

DBPassword=ci-only-password docker compose config --quiet
base_image=$(awk '$1 == "FROM" { print $2; exit }' docker/postgres/Dockerfile)
start_db "$source" "$base_image"
docker exec "$source" psql -X -v ON_ERROR_STOP=1 -U fixture_reader -d fixture_db -c \
  "CREATE TABLE public.film (film_id integer PRIMARY KEY, title text NOT NULL, release_year integer);
   INSERT INTO public.film VALUES (1, 'Synthetic Film', 2006);" >/dev/null
docker exec "$source" pg_dump -U fixture_reader -d fixture_db --format=tar --file=/tmp/fixture.tar

cp docker/postgres/Dockerfile docker/postgres/.dockerignore docker/postgres/restore_db.sh "$work/"
docker cp "$source:/tmp/fixture.tar" "$work/dvdrental.tar"
docker build --tag "$image" "$work"
start_db "$target" "$image"

film=$(docker exec "$target" psql -X -v ON_ERROR_STOP=1 -At -U fixture_reader -d fixture_db \
  -c "SELECT film_id, title, release_year FROM public.film ORDER BY film_id;")
test "$film" = '1|Synthetic Film|2006'
printf '%s\n' 'Synthetic DVD Rental-style fixture restored successfully.'
