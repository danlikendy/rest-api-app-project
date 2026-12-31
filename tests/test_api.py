import json
import secrets
import threading
from http.client import HTTPConnection
from urllib.parse import urlencode

import pytest

from directory import InMemoryDB, distance_km
from simple_app import db, make_server


@pytest.fixture(scope="module")
def api():
    key = secrets.token_hex(32)
    with make_server(key, 0) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()

        def get(path, token=key, method="GET"):
            conn = HTTPConnection(*server.server_address, timeout=3)
            try:
                conn.request(
                    method, path, headers={"X-API-Key": token} if token else {}
                )
                response = conn.getresponse()
                assert not response.getheader("Access-Control-Allow-Origin")
                body = response.read()
                assert key.encode() not in body
                if response.getheader("Content-Type").startswith("text/html"):
                    return response.status, body.decode()
                return response.status, json.loads(body)
            finally:
                conn.close()

        try:
            yield get
        finally:
            server.shutdown()
            thread.join(timeout=3)


def test_access(api):
    assert api("/organizations", None)[0] == 401
    assert api("/organizations", "wrong")[0] == 401
    assert api("/organizations", method="POST")[0] == 405
    assert api("/organizations/999")[0] == 404
    assert api("/unknown")[0] == 404
    assert api("/demo", None)[0] == 200
    with pytest.raises(ValueError):
        make_server("", 0)


@pytest.mark.parametrize(
    "route,count", [("buildings", 5), ("activities", 15), ("organizations", 8)]
)
def test_collections(api, route, count):
    status, rows = api("/" + route)
    assert status == 200 and len(rows) == count
    assert api("/" + route + "/1") == (200, rows[0])


def test_categories(api):
    for category, expected in [(5, [3, 4]), (7, [3, 4]), (8, [4]), (9, [])]:
        status, rows = api(f"/organizations/activity/{category}")
        assert status == 200 and [r["id"] for r in rows] == expected
    assert api("/organizations/activity/999")[0] == 404
    data = InMemoryDB()
    data.organizations[3]["activity_ids"] = [8]
    assert [o["id"] for o in data.get_organizations_by_activity(5)] == [3, 4]


@pytest.mark.parametrize(
    "field,value", [("parent_id", 8), ("parent_id", 999), ("level", 4)]
)
def test_reject_bad_hierarchy(field, value):
    data = InMemoryDB()
    data.activities[6][field] = value
    with pytest.raises(ValueError):
        data.validate()


def test_bad_building():
    data = InMemoryDB()
    data.organizations[0]["building_id"] = 999
    with pytest.raises(ValueError):
        data.validate()


def test_name(api):
    assert (
        api("/organizations/search/name?" + urlencode({"name": " рОгА "}))[1][0]["id"]
        == 1
    )
    assert api("/organizations/search/name?name=absent") == (200, [])


@pytest.mark.parametrize(
    "suffix",
    [
        "name?name=+",
        "name?name=a&name=b",
        "radius?latitude=0&longitude=0",
        "radius?latitude=NaN&longitude=0&radius_km=10",
        "rectangle?min_latitude=x&max_latitude=5&min_longitude=0&max_longitude=2",
        "rectangle?min_latitude=0&max_latitude=5&min_longitude=2&max_longitude=1",
        "rectangle?min_latitude=0&max_latitude=91&min_longitude=0&max_longitude=2",
        "rectangle?min_latitude=0&max_latitude=5&min_longitude=0&max_longitude=inf",
    ],
)
def test_invalid_queries(api, suffix):
    status, body = api("/organizations/search/" + suffix)
    assert status == 400 and "detail" in body


def test_shared_building_and_inclusive_bounds(api):
    point = "/organizations/search/rectangle?min_latitude=55.7558&max_latitude=55.7558&min_longitude=37.6176&max_longitude=37.6176"
    assert api(point) == api("/organizations/building/1")
    assert [r["id"] for r in api(point)[1]] == [1, 7]
    path = "/organizations/search/radius?latitude=55.7558&longitude=37.6176&radius_km="
    edge = distance_km(55.7558, 37.6176, 55.7539, 37.6208)
    assert len(api(path + str(edge))[1]) == 3
    assert len(api(path + str(edge - 1e-8))[1]) == 2
    assert len(api(path + "1")[1]) == 5


def test_spherical_distance():
    assert distance_km(0, 0, 0, 1) == pytest.approx(111.194927, abs=0.000001)
    assert distance_km(0, 180, 0, -180) == 0
    assert distance_km(90, 0, 90, 90) == 0
    assert db.search_organizations_by_radius(0, 0, 1) == []
