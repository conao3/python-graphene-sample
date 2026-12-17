# python-graphene-sample

A read-only [Graphene](https://graphene-python.org/) query example backed by
PostgreSQL and the [DVD Rental sample database](https://www.postgresqltutorial.com/postgresql-sample-database/).

![DVD Rental entity relationship diagram](./images/erd.png)

## Try the sample

Use Python 3.14, Docker with Compose, Make, curl, unzip, and PostgreSQL
client libraries (libpq, for example `libpq5` on Ubuntu). The sample accepts the existing `DBAddress`,
`DBPort`, `DBName`, `DBUsername`, and `DBPassword` environment variables.

1. Copy `.env.example` to `.env` and choose a local-only password.
2. Download the sample archive and initialize the database:

   ```sh
   make docker
   docker compose up --build -d
   ```

   PostgreSQL listens on host loopback by default; `DBBindAddress` can
   override that separately from `DBAddress` (the client host).
   PostgreSQL restores the archive only when its data directory is empty.
   A PostgreSQL 13 data directory must be backed up and migrated separately
   before reusing it with PostgreSQL 17; the sample does not migrate it.

3. Install the Python dependencies in a virtual environment, export the
   corresponding `DB*` settings to your shell, and query films:

   ```sh
   python3 -m venv .venv
   . .venv/bin/activate
   python -m pip install -r requirements.txt
   python sample.py --limit 3
   ```

   The CLI prints JSON containing film IDs, titles, and release years. It
   does not start a web server or change the database. When done, stop the
   Compose services with `docker compose stop`.

## Verify changes

- `make check` runs shell syntax checks, ShellCheck, Python compilation, and
  unit tests. PostgreSQL access is mocked.
- `make smoke` creates a synthetic PostgreSQL archive and tests restoring it
  into a freshly built image with a non-default database and role. It does
  not download the DVD Rental archive, expose a database port, or touch an
  existing database. Docker may pull the official PostgreSQL base image if
  it is not already cached.

## License

Apache License 2.0, © Naoya Yamashita. See [LICENSE](./LICENSE).
