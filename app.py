from flask import Flask, jsonify, request
import requests


def reset_inventory():
    global inventory, next_id
    inventory.clear()
    next_id = 1

app = Flask(__name__)


inventory = []
next_id = 1

def fetch_from_openfoodfacts(query):
    """Fetch real product data from OpenFoodFacts API"""
    url = f"https://world.openfoodfacts.net/api/v2/product/{query}"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == 1:
                product = data.get("product", {})
                return {
                    "product_name": product.get("product_name", "Unknown"),
                    "brands": product.get("brands", ""),
                    "ingredients_text": product.get("ingredients_text", ""),
                    "nutriscore_grade": product.get("nutriscore_grade", "")
                }
        return None
    except Exception:
        return None

@app.route('/inventory', methods=['GET'])
def get_inventory():
    return jsonify(inventory)

@app.route('/inventory/<int:item_id>', methods=['GET'])
def get_item(item_id):
    item = next((i for i in inventory if i['id'] == item_id), None)
    return jsonify(item) if item else (jsonify({"error": "Item not found"}), 404)

@app.route('/inventory', methods=['POST'])
def add_item():
    global next_id
    data = request.get_json() or {}
    if not data.get('name'):
        return jsonify({"error": "Name is required"}), 400
    
    barcode = data.get('barcode')
    api_data = fetch_from_openfoodfacts(barcode) or {} if barcode else {}
    
    item = {
        'id': next_id,
        'name': data.get('name'),
        'quantity': data.get('quantity', 0),
        'price': data.get('price', 0.0),
        **api_data
    }
    inventory.append(item)
    next_id += 1
    return jsonify(item), 201

@app.route('/inventory/<int:item_id>', methods=['PATCH'])
def update_item(item_id):
    item = next((i for i in inventory if i['id'] == item_id), None)
    if not item:
        return jsonify({"error": "Item not found"}), 404
    data = request.get_json() or {}
    for key, value in data.items():
        if key in item and key != 'id':
            item[key] = value
    return jsonify(item)

@app.route('/inventory/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    global inventory
    if not any(i['id'] == item_id for i in inventory):
        return jsonify({"error": "Item not found"}), 404
    inventory = [i for i in inventory if i['id'] != item_id]
    return jsonify({"message": "Item deleted"})

if __name__ == '__main__':
    print("Flask Inventory API running on http://127.0.0.1:5000")
    app.run(debug=True, port=5000)