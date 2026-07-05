import pytest
from app import app, fetch_from_openfoodfacts
from unittest.mock import patch, MagicMock

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        # Reset storage for each test
        app.inventory = [] if hasattr(app, 'inventory') else []
        app.next_id = 1 if hasattr(app, 'next_id') else 1
        yield client

def test_get_inventory_empty(client):
    response = client.get('/inventory')
    assert response.status_code == 200
    assert response.json == []

def test_add_item(client):
    response = client.post('/inventory', json={"name": "Test Product", "quantity": 10, "price": 5.99})
    assert response.status_code == 201
    assert response.json["name"] == "Test Product"

def test_get_item(client):
    client.post('/inventory', json={"name": "Test Item"})
    response = client.get('/inventory/1')
    assert response.status_code == 200
    assert response.json["name"] == "Test Item"

def test_update_item(client):
    client.post('/inventory', json={"name": "Test", "quantity": 5})
    response = client.patch('/inventory/1', json={"quantity": 20})
    assert response.status_code == 200
    assert response.json["quantity"] == 20

def test_delete_item(client):
    client.post('/inventory', json={"name": "To Delete"})
    response = client.delete('/inventory/1')
    assert response.status_code == 200

@patch('app.requests.get')
def test_fetch_from_openfoodfacts(mock_get):
    mock_get.return_value = MagicMock(
        status_code=200,
        json=lambda: {"status": 1, "product": {"product_name": "Mock Almond Milk"}}
    )
    result = fetch_from_openfoodfacts("123456")
    assert result["product_name"] == "Mock Almond Milk"