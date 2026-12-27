import pytest

from simple_app import db


def test_zero_radius_includes_same_building():
    b = db.buildings[0]
    expected = [o for o in db.organizations if o["building_id"] == b["id"]]
    assert expected
    assert db.search_organizations_by_radius(b["latitude"], b["longitude"], 0) == expected


@pytest.mark.parametrize("args", [(91, 0, 1), (0, -181, 1), (0, 0, -1), (0, 0, float("inf"))])
def test_invalid_search(args):
    with pytest.raises(ValueError):
        db.search_organizations_by_radius(*args)
