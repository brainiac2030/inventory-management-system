from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

inventory = []
next_id = 1


def reset_inventory():
    global inventory, next_id
    inventory = []
    next_id = 1


def fetch_from_openfoodfacts(barcode):
    """
    Fetch product information from OpenFoodFacts.
    """

    url = f"https://world.openfoodfacts.org/api/v3/product/{barcode}"

    headers = {
        "User-Agent": "InventoryManagementSystem"
    }

    print("========== OPEN FOOD FACTS ==========")
    print("Barcode:", barcode)
    print("URL:", url)

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=10
        )

        print("HTTP Status:", response.status_code)

        response.raise_for_status()

        data = response.json()

        print("API Response:")
        print(data)

        
        if data.get("product") is None:
            print("Product not found.")
            return None

        product = data["product"]

        return {
            "product_name": product.get("product_name", ""),
            "brands": product.get("brands", ""),
            "ingredients_text": product.get("ingredients_text", ""),
            "nutriscore_grade": product.get("nutriscore_grade", "")
        }

    except requests.exceptions.RequestException as e:
        print("Network/API Error:", e)
        return None

    except Exception as e:
        print("Unexpected Error:", e)
        return None


@app.route("/inventory", methods=["GET"])
def get_inventory():
    return jsonify(inventory), 200


@app.route("/inventory/<int:item_id>", methods=["GET"])
def get_item(item_id):

    item = next((i for i in inventory if i["id"] == item_id), None)

    if item is None:
        return jsonify({"error": "Item not found"}), 404

    return jsonify(item), 200


@app.route("/inventory", methods=["POST"])
def add_item():

    global next_id

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "error": "No JSON supplied."
        }), 400

    if not data.get("name"):
        return jsonify({
            "success": False,
            "error": "Name is required."
        }), 400

    barcode = data.get("barcode")

    api_data = {}

    if barcode:

        print("\nBarcode received:", barcode)

        result = fetch_from_openfoodfacts(barcode)

        if result:
            api_data = result

            if result.get("product_name"):
                data["name"] = result["product_name"]

    item = {
        "id": next_id,
        "name": data["name"],
        "quantity": data.get("quantity", 0),
        "price": data.get("price", 0.0),
        **api_data
    }

    inventory.append(item)

    next_id += 1

    return jsonify({
        "success": True,
        "data": item
    }), 201


@app.route("/inventory/<int:item_id>", methods=["PATCH"])
def update_item(item_id):

    item = next((i for i in inventory if i["id"] == item_id), None)

    if item is None:
        return jsonify({"error": "Item not found"}), 404

    data = request.get_json()

    if not data:
        return jsonify({"error": "No update data supplied"}), 400

    for key, value in data.items():

        if key != "id" and key in item:
            item[key] = value

    return jsonify(item), 200


@app.route("/inventory/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):

    global inventory

    item = next((i for i in inventory if i["id"] == item_id), None)

    if item is None:
        return jsonify({"error": "Item not found"}), 404

    inventory = [i for i in inventory if i["id"] != item_id]

    return jsonify({
        "success": True,
        "message": "Item deleted."
    }), 200


if __name__ == "__main__":
    print("Flask Inventory API running on http://127.0.0.1:5000")
    app.run(debug=True)