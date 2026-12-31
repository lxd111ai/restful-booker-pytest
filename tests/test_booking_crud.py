"""End-to-end CRUD flow against the locally running Restful Booker service."""

from copy import deepcopy

import allure
import pytest

from api.booking_api import BookingApi


@pytest.mark.e2e
@allure.epic("Restful Booker")
@allure.feature("Booking CRUD")
def test_booking_crud_lifecycle(api: BookingApi, created_booking: dict) -> None:
    """Create, read, fully update, partially update, then delete a booking."""
    booking_id = created_booking["id"]
    original = deepcopy(created_booking["payload"])

    # Read the booking created by the fixture and compare all business fields.
    with allure.step("查询新建预约并校验全部字段"):
        response = api.get_booking(booking_id)
    assert response.status_code == 200, response.text
    assert response.json() == original

    # PUT replaces the complete resource.
    updated = deepcopy(original)
    updated["firstname"] = "Updated"
    updated["totalprice"] = 225
    with allure.step("PUT 完整更新预约"):
        response = api.update_booking(booking_id, updated)
    assert response.status_code == 200, response.text

    response = api.get_booking(booking_id)
    assert response.status_code == 200, response.text
    assert response.json() == updated

    # PATCH changes one field; the remaining fields should stay unchanged.
    patched = {**updated, "additionalneeds": "Breakfast and Wi-Fi"}
    with allure.step("PATCH 修改单字段并确认其他字段保留"):
        response = api.partial_update_booking(
            booking_id, {"additionalneeds": "Breakfast and Wi-Fi"}
        )
    assert response.status_code == 200, response.text

    response = api.get_booking(booking_id)
    assert response.status_code == 200, response.text
    assert response.json() == patched

    # Verify the actual deletion result. Restful Booker returns 201 on DELETE.
    with allure.step("删除预约并查询确认资源不存在"):
        response = api.delete_booking(booking_id)
    assert response.status_code == 201, response.text

    response = api.get_booking(booking_id)
    assert response.status_code == 404, (
        f"预约删除后预期 404，实际为 {response.status_code}: {response.text}"
    )
