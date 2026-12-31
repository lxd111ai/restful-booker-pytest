"""Authentication behavior, including invalid credentials."""

from pathlib import Path
import os

import allure
import pytest
import yaml

from api.booking_api import BookingApi


PROJECT_ROOT = Path(__file__).resolve().parents[1]
with (PROJECT_ROOT / "data" / "booking_cases.yaml").open(encoding="utf-8") as file:
    CASES = yaml.safe_load(file)["invalid_credentials"]


@pytest.mark.e2e
@allure.epic("Restful Booker")
@allure.feature("Authentication")
@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_invalid_credentials_are_rejected(case: dict) -> None:
    client = BookingApi(
        os.getenv("BASE_URL", "http://localhost:3001"),
        timeout=float(os.getenv("API_TIMEOUT", "10")),
    )
    try:
        allure.dynamic.title(f"拒绝无效登录凭据：{case['id']}")
        response = client.authenticate(case["username"], case["password"])

        # This API returns HTTP 200 with a reason object for invalid credentials.
        assert response.status_code == 200
        assert response.json() == {"reason": "Bad credentials"}
    finally:
        client.close()
