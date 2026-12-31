"""Local HTTP adapter. Start with DIRECTORY_API_KEY set in the environment."""

import json
import os
import re
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from directory import InMemoryDB

db = InMemoryDB()
COLLECTIONS = {
    "organizations": (db.get_organizations, db.get_organization),
    "activities": (db.get_activities, db.get_activity),
    "buildings": (db.get_buildings, db.get_building),
}
SEARCH = {
    "name": (("name",), str, db.search_organizations_by_name),
    "radius": (
        ("latitude", "longitude", "radius_km"),
        float,
        db.search_organizations_by_radius,
    ),
    "rectangle": (
        ("min_latitude", "max_latitude", "min_longitude", "max_longitude"),
        float,
        db.search_organizations_by_rectangle,
    ),
}


def query(path, params):
    if path == "/" and not params:
        return {"message": "Organizations Directory API", "version": "1.1.0"}
    parts = path.removeprefix("/").split("/")
    if (
        len(parts) == 3
        and parts[:2] == ["organizations", "search"]
        and parts[2] in SEARCH
    ):
        keys, convert, lookup = SEARCH[parts[2]]
        if params.keys() != set(keys) or any(len(v) != 1 for v in params.values()):
            raise ValueError("Expected each parameter once")
        return lookup(*(convert(params[k][0]) for k in keys))
    if params:
        raise ValueError("Unexpected query parameters")
    if parts[0] not in COLLECTIONS:
        return None
    listing, detail = COLLECTIONS[parts[0]]
    if len(parts) == 1:
        return listing()
    if not re.fullmatch("[1-9][0-9]{0,17}", parts[-1]):
        return None
    key = int(parts[-1])
    if len(parts) == 2:
        return detail(key)
    if len(parts) == 3 and parts[0] == "organizations":
        if parts[1] == "activity" and db.get_activity(key):
            return db.get_organizations_by_activity(key)
        if parts[1] == "building" and db.get_building(key):
            return db.get_organizations_by_building(key)
    return None


class APIHandler(BaseHTTPRequestHandler):
    def log_request(self, code="-", size="-"):
        self.log_message("HTTP status %s", code)

    def reply(self, status, data, html=False):
        body = data if html else json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header(
            "Content-Type",
            ("text/html" if html else "application/json") + "; charset=utf-8",
        )
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if status == 405:
            self.send_header("Allow", "GET")
        if html:
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; connect-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
            )
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        if self.path == "/demo":
            return self.reply(
                200,
                Path(__file__).with_name("advanced_test.html").read_bytes(),
                html=True,
            )
        keys = self.headers.get_all("X-API-Key", [])
        if (
            len(keys) != 1
            or not keys[0].isascii()
            or not secrets.compare_digest(keys[0], self.server.api_key)
        ):
            return self.reply(401, {"detail": "Invalid API key"})
        try:
            target = urlsplit(self.path)
            params = parse_qs(
                target.query,
                keep_blank_values=True,
                strict_parsing=True,
                max_num_fields=4,
                errors="strict",
            )
            result = query(target.path, params)
        except ValueError:
            return self.reply(400, {"detail": "Invalid search parameters"})
        if result is None:
            return self.reply(404, {"detail": "Not found"})
        self.reply(200, result)

    def unsupported(self):
        self.reply(405, {"detail": "Only GET is supported"})

    do_HEAD = do_OPTIONS = do_PUT = do_POST = do_PATCH = do_DELETE = unsupported


def make_server(key, port=8000):
    if not re.fullmatch(r"[!-~]{32,256}", key):
        raise ValueError(
            "Set DIRECTORY_API_KEY to 32–256 printable ASCII characters without spaces"
        )
    server = ThreadingHTTPServer(("127.0.0.1", port), APIHandler)
    server.api_key = key
    return server


def run_server():
    try:
        server = make_server(os.environ.get("DIRECTORY_API_KEY", ""))
    except ValueError as error:
        raise SystemExit(str(error)) from None
    with server:
        print("Directory console at http://127.0.0.1:8000/demo")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    run_server()
