# Organizations Directory API

[Interactive distance study](https://danlikendy.github.io/rest-api-app-project/) · [HTTP adapter](simple_app.py) · [Directory model](directory.py) · [Tests](tests/)

A read-only Python service for searching eight sample organizations by building, name, activity, radius or rectangle. The directory lives in memory. Restarting loads the same five buildings and fifteen activities. No database server or runtime packages are required.

## Run locally

Use Python 3.11 or newer from the repository root. Generate a fresh key in a private terminal and start the server.

```bash
export DIRECTORY_API_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
python3 simple_app.py
```

Open [the local console](http://127.0.0.1:8000/demo) and supply the same key. To use a key from a password manager, set DIRECTORY_API_KEY to that value before starting the process. The console is served by the API. Opening the HTML file directly is unsupported.

The server accepts 32–256 printable ASCII characters without spaces and binds to 127.0.0.1. Only the console shell is public. Every JSON request requires one X-API-Key header. The console sends the key to the same origin only. The static GitHub Pages demo never needs credentials.

## Endpoints

All routes below use GET. Replace {id} with a positive integer.

| Path | Behavior |
|---|---|
| / | Service information |
| /organizations, /buildings, /activities | List sample records |
| /organizations/{id}, /buildings/{id}, /activities/{id} | Find one record |
| /organizations/building/{id} | All tenants of one building |
| /organizations/activity/{id} | Include descendants once per organization |
| /organizations/search/name | Case-insensitive substring in name |
| /organizations/search/radius | latitude, longitude, radius_km |
| /organizations/search/rectangle | min_latitude, max_latitude, min_longitude, max_longitude |

Use a client with the same environment variable. This example requests a one-kilometer radius.

```python
import json
import os
from urllib.request import Request, urlopen

url = "http://127.0.0.1:8000/organizations/search/radius?latitude=55.7558&longitude=37.6176&radius_km=1"
request = Request(url, headers={"X-API-Key": os.environ["DIRECTORY_API_KEY"]})
with urlopen(request, timeout=5) as response:
    print([row["id"] for row in json.load(response)])  # [1, 2, 6, 7, 8]
```

## Search semantics

- The haversine formula uses a spherical radius of 6,371 km. The radius is inclusive. Distance is computed once per building. Results follow dataset order. Zero distance includes all tenants at the center.
- Latitude ranges from −90 to 90 and longitude from −180 to 180 degrees. Rectangles include both edges. Split a rectangle crossing the antimeridian into two queries. Reversed bounds are rejected.
- Parent levels increase by one per edge up to level three. Duplicate IDs, invalid levels, dangling parents and missing organization references fail validation on startup.
- Valid empty searches return HTTP 200 and an empty list. Invalid search parameters return 400, missing or invalid credentials 401, unknown records or routes 404, and unsupported common methods 405.

## Verify

```bash
python3 -m pip install pytest
python3 -m pytest -q
```

Tests use a temporary loopback port and generated credentials. They cover HTTP responses, shared buildings, tree traversal, Unicode search, invalid inputs and geographic boundaries.

This local demonstration uses the Python standard library HTTP server. Keep it on loopback. It has no TLS, per-user authorization, persistent storage or rate limiting.
