# graphene-sample

![Erd](./images/erd.png)

Exploring GraphQL schema design with Graphene is easier against a realistic relational schema than toy in-memory lists. `graphene-sample` is a read-only Graphene GraphQL query example backed by PostgreSQL 17 and the classic DVD Rental database.

## Quick Start

Install Python dependencies, build the Docker image, and start the PostgreSQL 17 database:

```bash
python -m pip install -r requirements.txt
make docker
docker compose up --build -d
```

Run the sample GraphQL query script:

```bash
python sample.py --limit 3
```

Example output:

```json
{
  "actors": [
    {"actorId": 1, "firstName": "Penelope", "lastName": "Guiness"},
    {"actorId": 2, "firstName": "Nick", "lastName": "Wahlberg"},
    {"actorId": 3, "firstName": "Ed", "lastName": "Chase"}
  ]
}
```

## Verification Commands

- `make check`: runs static checks and unit verification.
- `make smoke`: executes an end-to-end smoke test against the running PostgreSQL container.

## License

Licensed under the [Apache-2.0 License](LICENSE). Copyright (c) conao3.
