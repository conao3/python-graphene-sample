"""Read-only Graphene sample for the DVD Rental database."""

import argparse
import json
import os
import sys

import graphene
import psycopg
from graphql import GraphQLError


class Film(graphene.ObjectType):
    film_id = graphene.Int(required=True)
    title = graphene.String(required=True)
    release_year = graphene.Int()


class Query(graphene.ObjectType):
    films = graphene.List(
        graphene.NonNull(Film), limit=graphene.Int(default_value=10), required=True
    )

    def resolve_films(root, info, limit):
        if limit is None or not 1 <= limit <= 100:
            raise GraphQLError("limit must be between 1 and 100")
        return info.context["fetch_films"](limit)


schema = graphene.Schema(query=Query)
FILMS_QUERY = """
query Films($limit: Int!) {
  films(limit: $limit) { filmId title releaseYear }
}
"""


def fetch_films(limit: int) -> list[Film]:
    """Use environment configuration and close the cursor and connection."""
    with (
        psycopg.connect(
            host=os.getenv("DBAddress", "localhost"),
            port=os.getenv("DBPort", "15432"),
            dbname=os.getenv("DBName", "root"),
            user=os.getenv("DBUsername", "root"),
            password=os.getenv("DBPassword"),
            connect_timeout=5,
            options="-c default_transaction_read_only=on",
        ) as connection,
        connection.cursor() as cursor,
    ):
        cursor.execute(
            "SELECT film_id, title, release_year FROM public.film ORDER BY film_id LIMIT %s",
            (limit,),
        )
        return [
            Film(film_id=film_id, title=title, release_year=year)
            for film_id, title, year in cursor.fetchall()
        ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=10, help="number of films (1–100)")
    args = parser.parse_args(argv)
    result = schema.execute(
        FILMS_QUERY,
        variable_values={"limit": args.limit},
        context_value={"fetch_films": fetch_films},
    )
    if result.errors:
        for error in result.errors:
            if isinstance(error.original_error, psycopg.Error):
                print(
                    "Could not read films from PostgreSQL. Check the database settings.",
                    file=sys.stderr,
                )
            else:
                print(error.message, file=sys.stderr)
        return 1
    print(json.dumps(result.data, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
