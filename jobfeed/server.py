"""Small read-only job API. Run with python -m jobfeed.server."""
import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from jobfeed.feed import load, search

DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


def make_server(host="127.0.0.1", port=8000, data_path=DEFAULT_DATA):
    """Load the dataset once and create a server; port=0 picks a free port."""
    jobs = load(data_path)

    class JobHandler(BaseHTTPRequestHandler):
        def send_json(self, status, body):
            payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self):
            request = urlsplit(self.path)
            if request.path == "/health":
                self.send_json(200, {"status": "ok"})
                return
            if request.path != "/jobs":
                self.send_json(404, {"error": "Not found"})
                return
            params = parse_qs(request.query, keep_blank_values=True)
            unsupported = set(params) - {"city", "q", "fresher_only"}
            if unsupported or any(len(values) != 1 for values in params.values()):
                self.send_json(400, {"error": "Use city, q, and fresher_only once each"})
                return
            fresher_only = params.get("fresher_only", ["true"])[0].casefold()
            if fresher_only not in {"true", "false"}:
                self.send_json(400, {"error": "fresher_only must be true or false"})
                return
            result = search(
                jobs,
                city=params.get("city", [None])[0],
                role_contains=params.get("q", [None])[0],
                fresher_only=fresher_only == "true",
            )
            self.send_json(200, result)

    return ThreadingHTTPServer((host, port), JobHandler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8000")))
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    args = parser.parse_args()
    with make_server(args.host, args.port, args.data) as server:
        print(f"Job API listening on {args.host}:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
