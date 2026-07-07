import pytest
from unittest.mock import patch, MagicMock

from app import app, reset_inventory, fetch_from_openfoodfacts



@pytest.fixture(autouse=True)
def clean_inventory():
    reset_inventory()
    yield


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client




def test_get_inventory_empty(client):
    response = client.get("/inventory")

    assert response.status_code == 200
    assert response.json == []


def test_add_item_success(client):

    response = client.post(
        "/inventory",
        json={
            "name": "Test Cereal",
            "quantity": 25,
            "price": 4.99
        }
    )

    assert response.status_code == 201
    assert response.json["success"] is True
    assert response.json["data"]["name"] == "Test Cereal"
    assert response.json["data"]["quantity"] == 25
    assert response.json["data"]["price"] == 4.99


def test_get_single_item(client):

    client.post("/inventory", json={"name": "Bread"})

    response = client.get("/inventory/1")

    assert response.status_code == 200
    assert response.json["name"] == "Bread"


def test_update_item(client):

    client.post(
        "/inventory",
        json={
            "name": "Old Item",
            "quantity": 10
        }
    )

    response = client.patch(
        "/inventory/1",
        json={
            "quantity": 50
        }
    )

    assert response.status_code == 200
    assert response.json["quantity"] == 50


def test_delete_item(client):

    client.post("/inventory", json={"name": "Delete Me"})

    response = client.delete("/inventory/1")

    assert response.status_code == 200
    assert response.json["success"] is True


def test_add_item_missing_name(client):

    response = client.post(
        "/inventory",
        json={
            "quantity": 10
        }
    )

    assert response.status_code == 400
    assert response.json["success"] is False




@patch("app.requests.get")
def test_fetch_from_openfoodfacts_success(mock_get):

    mock_response = MagicMock()

    mock_response.status_code = 200

    mock_response.raise_for_status.return_value = None

    mock_response.json.return_value = {
        "product": {
            "product_name": "Organic Almond Milk",
            "brands": "Silk",
            "ingredients_text": "Water, Almonds",
            "nutriscore_grade": "a"
        }
    }

    mock_get.return_value = mock_response

    result = fetch_from_openfoodfacts("3017624010701")

    assert result is not None
    assert result["product_name"] == "Organic Almond Milk"
    assert result["brands"] == "Silk"
    assert result["ingredients_text"] == "Water, Almonds"
    assert result["nutriscore_grade"] == "a"


@patch("app.requests.get")
def test_fetch_from_openfoodfacts_not_found(mock_get):

    mock_response = MagicMock()

    mock_response.status_code = 200

    mock_response.raise_for_status.return_value = None

    mock_response.json.return_value = {
        "product": None
    }

    mock_get.return_value = mock_response

    result = fetch_from_openfoodfacts("999999999999")

    assert result is None


@patch("app.fetch_from_openfoodfacts")
def test_add_item_with_barcode(mock_fetch, client):

    mock_fetch.return_value = {
        "product_name": "Nutella",
        "brands": "Ferrero",
        "ingredients_text": "Sugar, Palm Oil",
        "nutriscore_grade": "e"
    }

    response = client.post(
        "/inventory",
        json={
            "name": "Milk",
            "quantity": 20,
            "price": 3.99,
            "barcode": "3017624010701"
        }
    )

    assert response.status_code == 201

    data = response.json["data"]

    assert data["name"] == "Nutella"
    assert data["brands"] == "Ferrero"
    assert data["ingredients_text"] == "Sugar, Palm Oil"
    assert data["nutriscore_grade"] == "e"
    assert data["quantity"] == 20
    assert data["price"] == 3.99

    mock_fetch.assert_called_once_with("3017624010701")