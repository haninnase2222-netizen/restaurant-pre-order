
import pytest
from copy import deepcopy

from backend import app as app_module


@pytest.fixture
def setup_app(monkeypatch):
    """Reset application data before every test."""

    monkeypatch.setattr(
        app_module,
        "MENU",
        deepcopy([
            {"id": 1, "name": "Burger", "price": 5.0, "category": "Main"},
            {"id": 2, "name": "Pizza Slice", "price": 3.0, "category": "Main"},
            {"id": 3, "name": "Fries", "price": 2.0, "category": "Side"},
            {"id": 4, "name": "Orange Juice", "price": 2.0, "category": "Drink"}
        ])
    )

    monkeypatch.setattr(
        app_module,
        "ORDERS",
        deepcopy([
            {"id": 101, "customer": "Sara", "items": "Burger, Fries", "status": "Preparing"},
            {"id": 102, "customer": "Ahmad", "items": "Pizza Slice, Orange Juice", "status": "Preparing"}
        ])
    )

    monkeypatch.setattr(app_module, "NOTIFICATIONS", [])

    return app_module.app


# UNIT TESTING

def test_update_order_status_unit(setup_app):
    app = setup_app

    with app.test_request_context(
        "/api/orders/101/status",
        method="PUT",
        json={"status": "Ready"}
    ):
        response = app_module.update_order_status(101)

    data = response.get_json()

    assert data["order"]["status"] == "Ready"
    assert "Order #101 (Sara) is Ready!" in data["notifications"]


def test_order_not_found_unit(setup_app):
    app = setup_app

    with app.test_request_context(
        "/api/orders/999/status",
        method="PUT",
        json={"status": "Ready"}
    ):
        response, status_code = app_module.update_order_status(999)

    assert status_code == 404
    assert response.get_json()["error"] == "Order not found"


# INTEGRATION TESTING

def test_get_menu_integration(setup_app):
    client = setup_app.test_client()

    response = client.get("/api/menu")

    assert response.status_code == 200
    assert len(response.get_json()) == 4


def test_update_order_and_notifications_integration(setup_app):
    client = setup_app.test_client()

    update_response = client.put(
        "/api/orders/101/status",
        json={"status": "Ready"}
    )

    assert update_response.status_code == 200
    assert update_response.get_json()["order"]["status"] == "Ready"

    notifications_response = client.get("/api/notifications")
    data = notifications_response.get_json()

    assert notifications_response.status_code == 200
    assert len(data["notifications"]) == 1
    assert data["ready_orders"][0]["id"] == 101
