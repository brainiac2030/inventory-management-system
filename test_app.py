import pytest
from app import app, fetch_from_openfoodfacts
from unittest.mock import patch, MagicMock
import requests

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        # Reset global state for clean tests
        if hasattr(app, 'inventory'):
            app.inventory = []
        if hasattr(app, 'next_id'):
            app.next_id = 1
        yield client



def test_get_inventory_empty(client):
    """Test GET /inventory returns empty list initially"""
    response = client.get('/inventory')
    assert response.status_code == 200
    assert response.json == []

def test_add_item_success(client):
    """Test POST /inventory creates item"""
    response = client.post('/inventory', json={
        "name": "Test Cereal",
        "quantity": 25,
        "price": 4.99
    })
    assert response.status_code == 201
    data = response.json
    assert data["name"] == "Test Cereal"
    assert data["id"] == 1
    assert data["quantity"] == 25

def test_get_single_item(client):
    """Test GET /inventory/<id>"""
    client.post('/inventory', json={"name": "Test Item"})
    response = client.get('/inventory/1')
    assert response.status_code == 200
    assert response.json["name"] == "Test Item"

def test_update_item(client):
    """Test PATCH /inventory/<id>"""
    client.post('/inventory', json={"name": "Old Name", "quantity": 10})
    response = client.patch('/inventory/1', json={"quantity": 50, "price": 9.99})
    assert response.status_code == 200
    assert response.json["quantity"] == 50
    assert response.json["price"] == 9.99

def test_delete_item(client):
    """Test DELETE /inventory/<id>"""
    client.post('/inventory', json={"name": "To Delete"})
    response = client.delete('/inventory/1')
    assert response.status_code == 200
    assert response.json["message"] == "Item deleted"
    
    
    response = client.get('/inventory/1')
    assert response.status_code == 404



@patch('app.requests.get')
def test_fetch_from_openfoodfacts_success(mock_get):
    """Test successful OpenFoodFacts API call"""
    mock_get.return_value = MagicMock(
        status_code=200,
        json=lambda: {
            "status": 1,
            "product": {
                "product_name": "Organic Almond Milk",
                "brands": "Silk",
                "ingredients_text": "Water, almonds...",
                "nutriscore_grade": "A"
            }
        }
    )
    
    result = fetch_from_openfoodfacts("3017624010701")
    assert result is not None
    assert result["product_name"] == "Organic Almond Milk"
    assert result["brands"] == "Silk"

@patch('app.requests.get')
def test_fetch_from_openfoodfacts_not_found(mock_get):
    """Test handling when product not found"""
    mock_get.return_value = MagicMock(status_code=200, json=lambda: {"status": 0})
    result = fetch_from_openfoodfacts("999999999")
    assert result is None



def test_add_item_missing_name(client):
    """Test validation error"""
    response = client.post('/inventory', json={"quantity": 10})
    assert response.status_code == 400
    assert "error" in response.json
