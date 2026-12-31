"""Small requests-based client for the Restful Booker API."""

from __future__ import annotations

from typing import Any

import requests


class BookingApi:
    def __init__(self, base_url: str, timeout: float = 10) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        kwargs.setdefault("timeout", self.timeout)
        return self.session.request(method, f"{self.base_url}{path}", **kwargs)

    def authenticate(self, username: str, password: str) -> requests.Response:
        return self.request(
            "POST", "/auth", json={"username": username, "password": password}
        )

    def set_token(self, token: str) -> None:
        # Restful Booker authenticates protected operations with a token cookie.
        self.session.cookies.set("token", token)

    def create_booking(self, payload: dict) -> requests.Response:
        return self.request("POST", "/booking", json=payload)

    def get_booking(self, booking_id: int) -> requests.Response:
        return self.request("GET", f"/booking/{booking_id}")

    def list_bookings(self, params: dict | None = None) -> requests.Response:
        """List booking IDs, optionally filtered by guest or booking dates."""
        return self.request("GET", "/booking", params=params or {})

    def update_booking(self, booking_id: int, payload: dict) -> requests.Response:
        return self.request("PUT", f"/booking/{booking_id}", json=payload)

    def partial_update_booking(
        self, booking_id: int, payload: dict
    ) -> requests.Response:
        return self.request("PATCH", f"/booking/{booking_id}", json=payload)

    def delete_booking(self, booking_id: int) -> requests.Response:
        return self.request("DELETE", f"/booking/{booking_id}")

    def close(self) -> None:
        self.session.close()
