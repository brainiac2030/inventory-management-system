from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

# In-memory database
inventory = []
next_id = 1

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
    
    item = {
        'id': next_id,
        'name': data.get('name'),
        'quantity': data.get('quantity', 0),
        'price': data.get('price', 0.0)
    }
    inventory.append(item)
    next_id += 1
    return jsonify(item), 201



if __name__ == '__main__':
    app.run(debug=True, port=5000)