# Job Feed API

A lightweight Python API for searching job listings by city and role, with
fresher-friendly filtering, city normalization, and duplicate removal. Includes
a sample dataset of 325 fictional job posts.

Built with the Python standard library. No runtime dependencies are required.
Tested with Python 3.12.

## Getting started

From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m jobfeed.server
```

The API listens on port 8000. Open
[the example search](http://localhost:8000/jobs?city=Pune&q=analyst), or run:

```sh
curl 'http://localhost:8000/jobs?city=Pune&q=analyst'
curl 'http://localhost:8000/jobs?fresher_only=false'
curl 'http://localhost:8000/health'
```

Use `--host 127.0.0.1` for loopback-only access, `--port 9000` to change
the port, or `--data /absolute/path/jobs.json` to load another compatible file.
The default dataset path works independently of the working directory.
The CLI also honors the `PORT` environment variable.

## API

`GET /jobs` returns a JSON array, sorted by `posted_on` descending.

| Parameter | Default | Meaning |
| --- | --- | --- |
| `city` | All cities | Exact city match after trimming, case normalization, and aliases |
| `q` | All titles | Case-insensitive title substring; surrounding spaces ignored |
| `fresher_only` | `true` | `true` or `false`, case-insensitive |

Blank city and query values do not restrict results. No matches returns `[]`.
Unknown or repeated query parameters, and invalid boolean values, return a JSON
400 error. Unknown paths return a JSON 404 error. `GET /health` returns
`{"status": "ok"}`.

You can also search directly from Python:

```python
from jobfeed.feed import load, search

jobs = search(load(), city="Pune", role_contains="analyst", fresher_only=True)
```

Listings qualify for the fresher feed when their minimum required experience is
0 or 1 years. Fresher and internship labels count as 0.
City aliases include Bangalore → Bengaluru, Gurgaon → Gurugram,
Delhi → New Delhi, and Navi Mumbai → Mumbai.
Deduplication uses company + title + canonical city, ignoring case and surrounding
spaces. URLs do not participate in identity, so tracking parameters cannot create
duplicates. The first occurrence is retained. Search returns new dictionaries;
equal posting dates retain input order.

## Deployment
For a Python host, use `python -m jobfeed.server` as the start command.
There are no runtime packages to install. The host must route its public port to
the server's `PORT` value.

Alternatively, with Docker running:

```sh
docker build -t job-feed .
docker run --rm -p 8000:8000 job-feed
```

The container runs as a non-root user and includes a health check.
The Docker build has not been verified in this environment.

## Tests

```sh
python -m pytest -q
```

The test suite covers experience parsing, city aliases, duplicate handling,
search filters, result ordering, input preservation, and HTTP responses.

## Limitations

This is a small demonstration API using the standard-library HTTP server.
There is no authentication, database, pagination, or production load testing.
The dataset is loaded once on startup; restart after changing it.
Input records are assumed to follow the supplied schema, including ISO dates.
Duplicate identity can collapse separate openings with the same company, title,
and city.

## Project notes

- [Change notes](NOTES.md)
- [AI assistance and prompts](PROMPTS.md)
