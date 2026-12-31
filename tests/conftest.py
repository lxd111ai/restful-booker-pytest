"""Shared fixtures for Restful Booker API tests."""

from __future__ import annotations

from datetime import date, timedelta
import os
from pathlib import Path
import sys
from typing import Iterator
import warnings

import pytest
import requests

# Ensure imports work when pytest is started through the virtualenv's Scripts path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from api.booking_api import BookingApi


@pytest.fixture(scope="session")
def api() -> Iterator[BookingApi]:
    """Create an API client and authenticate once for this pytest session."""
    client = BookingApi(
        base_url=os.getenv("BASE_URL", "http://localhost:3001"),
        timeout=float(os.getenv("API_TIMEOUT", "10")),
    )
    username = os.getenv("BOOKER_USERNAME", "admin")
    password = os.getenv("BOOKER_PASSWORD", "password123")

    try:
        response = client.authenticate(username, password)
        assert response.status_code == 200, (
            "Restful Booker 登录失败："
            f"HTTP {response.status_code}，响应：{response.text}"
        )
        token = response.json().get("token")
        assert token, f"登录响应中没有 token：{response.text}"
        client.set_token(token)
        yield client
    except requests.RequestException as exc:
        pytest.fail(
            f"无法连接 Restful Booker ({client.base_url})：{exc}。"
            "请先启动被测服务，并检查 /ping 接口。"
        )
    finally:
        client.close()


@pytest.fixture
def unauthenticated_api() -> Iterator[BookingApi]:
    """Return a client without a token for authorization negative cases."""
    client = BookingApi(
        base_url=os.getenv("BASE_URL", "http://localhost:3001"),
        timeout=float(os.getenv("API_TIMEOUT", "10")),
    )
    try:
        yield client
    finally:
        client.close()


@pytest.fixture
def booking_payload() -> dict:
    """Build unique data for each run so repeated runs do not collide."""
    suffix = os.urandom(4).hex()
    checkin = date.today() + timedelta(days=30)
    checkout = checkin + timedelta(days=2)
    return {
        "firstname": "Pytest",
        "lastname": f"Guest-{suffix}",
        "totalprice": 180,
        "depositpaid": True,
        "bookingdates": {
            "checkin": checkin.isoformat(),
            "checkout": checkout.isoformat(),
        },
        "additionalneeds": "Breakfast",
    }


@pytest.fixture
def created_booking(api: BookingApi, booking_payload: dict) -> Iterator[dict]:
    """Create one booking and try to delete it during teardown, even on failure."""
    response = api.create_booking(booking_payload)
    assert response.status_code == 200, (
        f"创建预约失败：HTTP {response.status_code}，响应：{response.text}"
    )
    booking_id = response.json().get("bookingid")
    assert isinstance(booking_id, int), f"响应中没有有效 bookingid：{response.text}"

    record = {
        "id": booking_id,
        "payload": booking_payload,
        "create_response": response.json(),
    }
    try:
        yield record
    finally:
        # If the CRUD test already deleted it, GET returns 404 and cleanup is done.
        try:
            current = api.get_booking(booking_id)
            if current.status_code == 200:
                api.delete_booking(booking_id)
        except requests.RequestException as exc:
            # Keep the original assertion visible, but report a cleanup problem.
            warnings.warn(f"清理预约 {booking_id} 时请求失败：{exc}", RuntimeWarning)
