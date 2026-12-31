"""Filter the booking ID list by guest names and booking dates."""

from datetime import date, timedelta
from pathlib import Path

import allure
import pytest
import yaml

from api.booking_api import BookingApi


PROJECT_ROOT = Path(__file__).resolve().parents[1]
with (PROJECT_ROOT / "data" / "booking_search_cases.yaml").open(
    encoding="utf-8"
) as file:
    SEARCH_CASES = yaml.safe_load(file)["booking_search_cases"]


def _value_at_path(payload: dict, path: str) -> str:
    value = payload
    for part in path.split("."):
        value = value[part]
    return value


@pytest.mark.e2e
@allure.epic("Restful Booker")
@allure.feature("Booking search")
@pytest.mark.parametrize(
    "case", SEARCH_CASES, ids=[case["id"] for case in SEARCH_CASES]
)
def test_booking_filter_returns_matching_booking(
    api: BookingApi, created_booking: dict, case: dict
) -> None:
    payload = created_booking["payload"]
    value = _value_at_path(payload, case["value_path"])
    if case["offset_days"]:
        value = (
            date.fromisoformat(value) + timedelta(days=case["offset_days"])
        ).isoformat()

    response = api.list_bookings({case["query_param"]: value})
    assert response.status_code == 200, response.text
    assert isinstance(response.json(), list)

    matching_ids = {item["bookingid"] for item in response.json()}
    assert created_booking["id"] in matching_ids


@pytest.mark.e2e
@allure.epic("Restful Booker")
@allure.feature("Booking search")
def test_booking_filter_with_no_match_returns_empty_list(api: BookingApi) -> None:
    response = api.list_bookings({"lastname": "NoSuchGuest-7c29f4a1"})
    assert response.status_code == 200, response.text
    assert response.json() == []
