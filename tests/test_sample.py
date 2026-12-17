import contextlib
import io
import json
import os
import unittest
from unittest.mock import MagicMock, Mock, patch

import psycopg

import sample


class GrapheneSampleTests(unittest.TestCase):
    def test_schema_default_and_fields(self):
        fetch = Mock(
            return_value=[sample.Film(film_id=3, title="Example", release_year=None)]
        )
        result = sample.schema.execute(
            "{ films { filmId title releaseYear } }",
            context_value={"fetch_films": fetch},
        )
        self.assertIsNone(result.errors)
        self.assertEqual(
            result.data,
            {"films": [{"filmId": 3, "title": "Example", "releaseYear": None}]},
        )
        fetch.assert_called_once_with(10)

    def test_invalid_limits_do_not_query_database(self):
        for raw in ("0", "101", "null"):
            with self.subTest(raw=raw):
                fetch = Mock()
                result = sample.schema.execute(
                    "{ films(limit: " + raw + ") { filmId } }",
                    context_value={"fetch_films": fetch},
                )
                self.assertIn(
                    "limit must be between 1 and 100", result.errors[0].message
                )
                fetch.assert_not_called()

    def test_database_query_binds_limit_and_releases_resources(self):
        connection = MagicMock()
        cursor_manager = connection.__enter__.return_value.cursor.return_value
        cursor = cursor_manager.__enter__.return_value
        cursor.fetchall.return_value = [(3, "Example", 2006)]
        with (
            patch.dict(
                os.environ, {"DBName": "fixture", "DBUsername": "reader"}, clear=True
            ),
            patch.object(sample.psycopg, "connect", return_value=connection) as connect,
        ):
            films = sample.fetch_films(7)
        self.assertEqual(
            [(film.film_id, film.title, film.release_year) for film in films],
            [(3, "Example", 2006)],
        )
        self.assertEqual(connect.call_args.kwargs["dbname"], "fixture")
        self.assertEqual(connect.call_args.kwargs["user"], "reader")
        self.assertIn(
            "default_transaction_read_only=on", connect.call_args.kwargs["options"]
        )
        sql, arguments = cursor.execute.call_args.args
        self.assertIn("LIMIT %s", sql)
        self.assertEqual(arguments, (7,))
        cursor_manager.__exit__.assert_called_once()
        connection.__exit__.assert_called_once()

    def test_cli_emits_json(self):
        output = io.StringIO()
        with (
            patch.object(
                sample,
                "fetch_films",
                return_value=[sample.Film(film_id=1, title="Example")],
            ) as fetch,
            contextlib.redirect_stdout(output),
        ):
            self.assertEqual(sample.main(["--limit", "1"]), 0)
        self.assertEqual(json.loads(output.getvalue())["films"][0]["title"], "Example")
        fetch.assert_called_once_with(1)

    def test_cli_redacts_database_error(self):
        output = io.StringIO()
        diagnostics = io.StringIO()
        with (
            patch.object(
                sample,
                "fetch_films",
                side_effect=psycopg.OperationalError("private detail"),
            ),
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(diagnostics),
        ):
            self.assertEqual(sample.main([]), 1)
        self.assertEqual(output.getvalue(), "")
        self.assertIn("Could not read films from PostgreSQL", diagnostics.getvalue())
        self.assertNotIn("private detail", diagnostics.getvalue())


if __name__ == "__main__":
    unittest.main()
