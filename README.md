# Job feed — Beep hiring task

Backend track: fixes the starter's three bugs and adds a searchable JSON API.
The dataset contains 325 fictional job posts. No runtime dependencies are needed;
Python 3.12 was used for verification.

## Run locally

From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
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

## API and search contract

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

Python callers can import the required signature unchanged:

```python
from jobfeed.feed import load, search

jobs = search(load(), city="Pune", role_contains="analyst", fresher_only=True)
```

Freshers accept a minimum of 0 or 1 years; fresher/intern labels count as 0.
City aliases include Bangalore → Bengaluru, Gurgaon → Gurugram,
Delhi → New Delhi, and Navi Mumbai → Mumbai.
Deduplication uses company + title + canonical city, ignoring case and surrounding
spaces. URLs do not participate in identity, so tracking parameters cannot create
duplicates. The first occurrence is retained. Search returns new dictionaries;
equal posting dates retain input order. Existing public function names are preserved.

## Deploy yourself

This repo is ready to push; it has not been published or deployed.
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

Create an empty public GitHub repository, then replace YOUR_USERNAME below:

```sh
git remote add origin https://github.com/YOUR_USERNAME/job-feed-starter.git
git push -u origin codex/backend-job-search
```

Select that branch when configuring your deployment.

## Verification and limits

The original run reproduced all 3 failures; after the fixes, all 30 tests pass.
The supplied `tests/test_feed.py` is unchanged. New tests cover search filters,
aliases, duplicate handling, input preservation, dates, and real HTTP responses.
Package installation failed because the package index was unreachable; verification
used the already-installed Python 3.12 / pytest 7.4.3.

This is a small demonstration API using the standard-library HTTP server.
There is no authentication, database, pagination, or production load testing.
The dataset is loaded once on startup; restart after changing it.
Input records are assumed to follow the supplied schema, including ISO dates.
Duplicate identity can collapse separate openings with the same company, title,
and city, matching the starter's specified identity rule.

See [NOTES.md](NOTES.md) for the required change summary and
[PROMPTS.md](PROMPTS.md) for AI disclosure. Submit your public GitHub URL as
“link to your answer sheet” and your live URL, if deployed, under “Your answers”
in the [submission form](https://app.youform.com/forms/zp9defmm?track=en).
Deadline supplied in the task: 10 December 2026, 11:59 pm IST.
Personal details such as joining date, commute, goals, and expected CTC must be
filled in by you.
