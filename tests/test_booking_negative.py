"""Negative cases for validation and write authorization."""

from pathlib import Path

import allure
import pytest
import yaml

from api.booking_api import BookingApi


PROJECT_ROOT = Path(__file__).resolve().parents[1]
with (PROJECT_ROOT / "data" / "booking_cases.yaml").open(encoding="utf-8") as file:
    CASES = yaml.safe_load(file)


@pytest.mark.e2e
@allure.epic("Restful Booker")
@allure.feature("Booking validation")
@pytest.mark.parametrize(
    "case",
    CASES["invalid_booking_payloads"],
    ids=[case["id"] for case in CASES["invalid_booking_payloads"]],
)
def test_invalid_booking_payload_is_rejected(api: BookingApi, case: dict) -> None:
    allure.dynamic.title(f"拒绝无效预约数据：{case['id']}")
    response = api.create_booking(case["payload"])

    # The current Restful Booker implementation responds 500 for these validation errors.
    assert response.status_code == case["expected_status"]


@pytest.mark.e2e
@allure.epic("Restful Booker")
@allure.feature("Booking authorization")
@pytest.mark.parametrize("method", CASES["unauthorized_methods"])
def test_write_methods_require_authentication(
    api: BookingApi,
    unauthenticated_api: BookingApi,
    created_booking: dict,
    booking_payload: dict,
    method: str,
) -> None:
    booking_id = created_booking["id"]
    path = f"/booking/{booking_id}"
    kwargs = {}
    if method == "PUT":
        kwargs["json"] = booking_payload
    elif method == "PATCH":
        kwargs["json"] = {"additionalneeds": "Unauthorized update"}

    response = unauthenticated_api.request(method, path, **kwargs)
    assert response.status_code == 403, response.text

    # A rejected write must not change or remove the original booking.
    after = api.get_booking(booking_id)
    assert after.status_code == 200
    assert after.json() == created_booking["payload"]


@pytest.mark.e2e
@allure.epic("Restful Booker")
@allure.feature("Booking not found")
def test_get_unknown_booking_returns_404(api: BookingApi) -> None:
    response = api.get_booking(2147483647)
    assert response.status_code == 404
