import requests
import argparse
import sys

BASE_URL = "http://127.0.0.1:5000"

def get_inventory():
    try:
        response = requests.get(f"{BASE_URL}/inventory")
        print(response.json())
    except Exception as e:
        print(f"Error: {e}")

def get_item(item_id):
    try:
        response = requests.get(f"{BASE_URL}/inventory/{item_id}")
        print(response.json())
    except Exception as e:
        print(f"Error: {e}")

def add_item(name, quantity=0, price=0.0, barcode=None):
    data = {"name": name, "quantity": quantity, "price": price}
    if barcode:
        data["barcode"] = barcode
    try:
        response = requests.post(f"{BASE_URL}/inventory", json=data)
        print(response.json())
    except Exception as e:
        print(f"Error: {e}")

def update_item(item_id, quantity=None, price=None):
    data = {}
    if quantity is not None:
        data["quantity"] = quantity
    if price is not None:
        data["price"] = price
    if not data:
        print("No update data provided")
        return
    try:
        response = requests.patch(f"{BASE_URL}/inventory/{item_id}", json=data)
        print(response.json())
    except Exception as e:
        print(f"Error: {e}")

def delete_item(item_id):
    try:
        response = requests.delete(f"{BASE_URL}/inventory/{item_id}")
        print(response.json())
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Inventory Management CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List all items")
    
    get_p = subparsers.add_parser("get", help="Get item by ID")
    get_p.add_argument("id", type=int)
    
    add_p = subparsers.add_parser("add", help="Add new item")
    add_p.add_argument("name")
    add_p.add_argument("-q", "--quantity", type=int, default=0)
    add_p.add_argument("-p", "--price", type=float, default=0.0)
    add_p.add_argument("-b", "--barcode", help="Barcode for OpenFoodFacts lookup")
    
    upd_p = subparsers.add_parser("update", help="Update item")
    upd_p.add_argument("id", type=int)
    upd_p.add_argument("-q", "--quantity", type=int)
    upd_p.add_argument("-p", "--price", type=float)
    
    del_p = subparsers.add_parser("delete", help="Delete item")
    del_p.add_argument("id", type=int)

    args = parser.parse_args()

    if args.command == "list":
        get_inventory()
    elif args.command == "get":
        get_item(args.id)
    elif args.command == "add":
        add_item(args.name, args.quantity, args.price, args.barcode)
    elif args.command == "update":
        update_item(args.id, args.quantity, args.price)
    elif args.command == "delete":
        delete_item(args.id)