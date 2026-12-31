"""Read-only synthetic directory with validated relationships."""

import math

FIXTURE_TIME = "2025-01-01T00:00:00Z"


def check_point(lat, lng):
    if not (-90 <= lat <= 90 and -180 <= lng <= 180):
        raise ValueError("Invalid latitude or longitude")


def distance_km(lat, lng, other_lat, other_lng):
    """Great-circle distance on a sphere of radius 6,371 km."""
    check_point(lat, lng)
    check_point(other_lat, other_lng)
    a, b = map(math.radians, (lat, other_lat))
    delta = (other_lng - lng + 180) % 360 - 180
    h = math.sin((b - a) / 2) ** 2
    if abs(lat) != 90 and abs(other_lat) != 90:
        h += math.cos(a) * math.cos(b) * math.sin(math.radians(delta) / 2) ** 2
    return 12742 * math.asin(math.sqrt(min(1, h)))


def index_by_id(rows):
    index = {row["id"]: row for row in rows}
    if len(index) != len(rows) or any(type(k) is not int or k < 1 for k in index):
        raise ValueError("Expected unique positive IDs")
    return index


class InMemoryDB:
    def __init__(self):
        self.buildings = [
            {
                "id": 1,
                "address": "г. Москва, ул. Ленина, д. 1, офис 3",
                "latitude": 55.7558,
                "longitude": 37.6176,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 2,
                "address": "г. Москва, ул. Тверская, д. 15",
                "latitude": 55.7616,
                "longitude": 37.6094,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 3,
                "address": "г. Москва, ул. Арбат, д. 25",
                "latitude": 55.7522,
                "longitude": 37.5914,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 4,
                "address": "г. Москва, ул. Блюхера, д. 32/1",
                "latitude": 55.7890,
                "longitude": 37.6123,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 5,
                "address": "г. Москва, ул. Красная Площадь, д. 1",
                "latitude": 55.7539,
                "longitude": 37.6208,
                "created_at": FIXTURE_TIME,
            },
        ]

        self.activities = [
            {
                "id": 1,
                "name": "Еда",
                "parent_id": None,
                "level": 1,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 2,
                "name": "Мясная продукция",
                "parent_id": 1,
                "level": 2,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 3,
                "name": "Молочная продукция",
                "parent_id": 1,
                "level": 2,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 4,
                "name": "Овощи и фрукты",
                "parent_id": 1,
                "level": 2,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 5,
                "name": "Автомобили",
                "parent_id": None,
                "level": 1,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 6,
                "name": "Грузовые",
                "parent_id": 5,
                "level": 2,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 7,
                "name": "Легковые",
                "parent_id": 5,
                "level": 2,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 8,
                "name": "Запчасти",
                "parent_id": 7,
                "level": 3,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 9,
                "name": "Аксессуары",
                "parent_id": 7,
                "level": 3,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 10,
                "name": "Одежда",
                "parent_id": None,
                "level": 1,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 11,
                "name": "Мужская одежда",
                "parent_id": 10,
                "level": 2,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 12,
                "name": "Женская одежда",
                "parent_id": 10,
                "level": 2,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 13,
                "name": "Услуги",
                "parent_id": None,
                "level": 1,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 14,
                "name": "Ремонт",
                "parent_id": 13,
                "level": 2,
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 15,
                "name": "Консультации",
                "parent_id": 13,
                "level": 2,
                "created_at": FIXTURE_TIME,
            },
        ]

        self.organizations = [
            {
                "id": 1,
                "name": 'ООО "Рога и Копыта"',
                "building_id": 1,
                "phone_numbers": ["2-222-222", "3-333-333", "8-923-666-13-13"],
                "activity_ids": [1, 2],
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 2,
                "name": 'ИП "Молочный рай"',
                "building_id": 2,
                "phone_numbers": ["4-444-444", "8-999-123-45-67"],
                "activity_ids": [1, 3],
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 3,
                "name": 'ЗАО "АвтоМир"',
                "building_id": 3,
                "phone_numbers": ["5-555-555"],
                "activity_ids": [5, 6, 7],
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 4,
                "name": 'ООО "АвтоЗапчасти"',
                "building_id": 3,
                "phone_numbers": ["6-666-666", "8-888-888-88-88"],
                "activity_ids": [7, 8],
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 5,
                "name": 'ИП "Модная одежда"',
                "building_id": 4,
                "phone_numbers": ["7-777-777"],
                "activity_ids": [10, 11, 12],
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 6,
                "name": 'ООО "Ремонт и сервис"',
                "building_id": 5,
                "phone_numbers": ["8-888-888", "9-999-999"],
                "activity_ids": [13, 14],
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 7,
                "name": 'ИП "Консультант"',
                "building_id": 1,
                "phone_numbers": ["1-111-111"],
                "activity_ids": [13, 15],
                "created_at": FIXTURE_TIME,
            },
            {
                "id": 8,
                "name": 'ООО "Свежие овощи"',
                "building_id": 2,
                "phone_numbers": ["2-333-444"],
                "activity_ids": [1, 4],
                "created_at": FIXTURE_TIME,
            },
        ]

        self.validate()

    def validate(self):
        self._buildings = index_by_id(self.buildings)
        self._organizations = index_by_id(self.organizations)
        self._activities = index_by_id(self.activities)
        for row in self.buildings:
            check_point(row["latitude"], row["longitude"])
        self._children = {key: set() for key in self._activities}
        for row in self.activities:
            parent = row["parent_id"]
            level = row["level"]
            if level not in (1, 2, 3) or (parent is None) != (level == 1):
                raise ValueError("Invalid activity level")
            if parent is not None:
                if (
                    parent not in self._activities
                    or self._activities[parent]["level"] != level - 1
                ):
                    raise ValueError("Invalid activity parent")
                self._children[parent].add(row["id"])
        for row in self.organizations:
            if (
                row["building_id"] not in self._buildings
                or not set(row["activity_ids"]) <= self._activities.keys()
            ):
                raise ValueError("Invalid organization reference")

    def get_organizations(self):
        return self.organizations

    def get_organization(self, org_id):
        return self._organizations.get(org_id)

    def get_buildings(self):
        return self.buildings

    def get_building(self, building_id):
        return self._buildings.get(building_id)

    def get_activities(self):
        return self.activities

    def get_activity(self, activity_id):
        return self._activities.get(activity_id)

    def get_organizations_by_building(self, building_id):
        return [o for o in self.organizations if o["building_id"] == building_id]

    def get_organizations_by_activity(self, activity_id):
        pending = [activity_id]
        included = set()
        while pending:
            current = pending.pop()
            included.add(current)
            pending.extend(self._children.get(current, ()))
        return [
            o for o in self.organizations if not included.isdisjoint(o["activity_ids"])
        ]

    def search_organizations_by_name(self, name):
        term = name.strip().casefold()
        if not term:
            raise ValueError("Expected a nonempty name")
        return [o for o in self.organizations if term in o["name"].casefold()]

    def _within(self, contains):
        ids = {
            b["id"] for b in self.buildings if contains(b["latitude"], b["longitude"])
        }
        return [o for o in self.organizations if o["building_id"] in ids]

    def search_organizations_by_radius(self, lat, lng, radius_km):
        check_point(lat, lng)
        if not math.isfinite(radius_km) or radius_km < 0:
            raise ValueError("Invalid radius")
        return self._within(lambda a, b: distance_km(lat, lng, a, b) <= radius_km)

    def search_organizations_by_rectangle(self, min_lat, max_lat, min_lng, max_lng):
        check_point(min_lat, min_lng)
        check_point(max_lat, max_lng)
        if min_lat > max_lat or min_lng > max_lng:
            raise ValueError("Reversed bounds")
        return self._within(
            lambda a, b: min_lat <= a <= max_lat and min_lng <= b <= max_lng
        )
