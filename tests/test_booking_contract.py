"""Validate response shapes against the checked-in JSON Schema."""

import json
from pathlib import Path

import allure
import jsonschema
import pytest

from api.booking_api import BookingApi


PROJECT_ROOT = Path(__file__).resolve().parents[1]
with (PROJECT_ROOT / "data" / "schemas" / "booking.schema.json").open(
    encoding="utf-8"
) as file:
    SCHEMA = json.load(file)


def _validate_schema(instance: object, definition: str) -> None:
    schema = {
        "$schema": SCHEMA["$schema"],
        "$ref": f"#/$defs/{definition}",
        "$defs": SCHEMA["$defs"],
    }
    jsonschema.validate(instance, schema)


@pytest.mark.e2e
@allure.epic("Restful Booker")
@allure.feature("Response contract")
def test_create_booking_response_matches_schema(created_booking: dict) -> None:
    _validate_schema(created_booking["create_response"], "bookingCreateResponse")


@pytest.mark.e2e
@allure.epic("Restful Booker")
@allure.feature("Response contract")
def test_get_booking_response_matches_schema(
    api: BookingApi, created_booking: dict
) -> None:
    response = api.get_booking(created_booking["id"])
    assert response.status_code == 200, response.text
    _validate_schema(response.json(), "booking")


@pytest.mark.e2e
@allure.epic("Restful Booker")
@allure.feature("Response contract")
def test_booking_id_list_matches_schema(
    api: BookingApi, created_booking: dict
) -> None:
    response = api.list_bookings()
    assert response.status_code == 200, response.text
    _validate_schema(response.json(), "bookingIdList")
    assert created_booking["id"] in {
        item["bookingid"] for item in response.json()
    }
