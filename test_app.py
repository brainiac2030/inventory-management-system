import pytest
from app import app, fetch_from_openfoodfacts, reset_inventory   
from unittest.mock import patch, MagicMock

@pytest.fixture(autouse=True)
def clean_inventory():
    reset_inventory()
    yield

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client



def test_get_inventory_empty(client):
    response = client.get('/inventory')
    assert response.status_code == 200
    assert response.json == []

def test_add_item_success(client):
    response = client.post('/inventory', json={
        "name": "Test Cereal",
        "quantity": 25,
        "price": 4.99
    })
    assert response.status_code == 201
    assert response.json["name"] == "Test Cereal"

def test_get_single_item(client):
    client.post('/inventory', json={"name": "Test Item"})
    response = client.get('/inventory/1')
    assert response.status_code == 200
    assert response.json["name"] == "Test Item"

def test_update_item(client):
    client.post('/inventory', json={"name": "Old", "quantity": 10})
    response = client.patch('/inventory/1', json={"quantity": 50})
    assert response.status_code == 200
    assert response.json["quantity"] == 50

def test_delete_item(client):
    client.post('/inventory', json={"name": "Delete Me"})
    response = client.delete('/inventory/1')
    assert response.status_code == 200


@patch('app.requests.get')
def test_fetch_from_openfoodfacts_success(mock_get):
    mock_get.return_value = MagicMock(
        status_code=200,
        json=lambda: {"status": 1, "product": {"product_name": "Organic Almond Milk", "brands": "Silk"}}
    )
    result = fetch_from_openfoodfacts("3017624010701")
    assert result["product_name"] == "Organic Almond Milk"

@patch('app.requests.get')
def test_fetch_from_openfoodfacts_not_found(mock_get):
    mock_get.return_value = MagicMock(status_code=200, json=lambda: {"status": 0})
    assert fetch_from_openfoodfacts("999") is None

def test_add_item_missing_name(client):
    response = client.post('/inventory', json={"quantity": 10})
    assert response.status_code == 400