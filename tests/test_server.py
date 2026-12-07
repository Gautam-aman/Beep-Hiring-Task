import json
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from jobfeed.feed import load, search
from jobfeed.server import DEFAULT_DATA, make_server


@pytest.fixture
def api():
    with make_server(port=0) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join(timeout=5)


@pytest.mark.parametrize("path, filters", [
    ("/jobs", {}),
    ("/jobs?city=Pune&q=analyst", {"city": "Pune", "role_contains": "analyst"}),
    ("/jobs?city=bangalore", {"city": "bangalore"}),
    ("/jobs?fresher_only=false", {"fresher_only": False}),
    ("/jobs?city=%20PUNE%20&q=Data%20Analyst",
     {"city": " PUNE ", "role_contains": "Data Analyst"}),
    ("/jobs?city=Atlantis", {"city": "Atlantis"}),
])
def test_jobs_endpoint(api, path, filters):
    with urlopen(api + path, timeout=5) as response:
        payload = response.read()
        assert response.status == 200
        assert response.headers.get_content_type() == "application/json"
        assert int(response.headers["Content-Length"]) == len(payload)
        assert json.loads(payload) == search(load(DEFAULT_DATA), **filters)


@pytest.mark.parametrize("path, status", [
    ("/missing", 404), ("/jobs?fresher_only=maybe", 400),
    ("/jobs?city=Pune&city=Mumbai", 400), ("/jobs?typo=x", 400),
])
def test_json_errors(api, path, status):
    with pytest.raises(HTTPError) as error:
        urlopen(api + path, timeout=5)
    with error.value as response:
        assert response.code == status
        assert "error" in json.load(response)


def test_health(api):
    with urlopen(api + "/health", timeout=5) as response:
        assert json.load(response) == {"status": "ok"}


def test_default_data_path_does_not_depend_on_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with make_server(port=0) as server:
        assert server.server_port > 0
