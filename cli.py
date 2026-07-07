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
    parser = argparse.ArgumentParser(
        description="Inventory Management System - CLI Tool",
        epilog="""Examples:
  python cli.py add "Laptop" -q 5 -p 899.99
  python cli.py add "Milk" -q 20 -p 3.99 -b 3017624010701
  python cli.py list
  python cli.py get 1"""
    )
    
    subparsers = parser.add_subparsers(dest="command", required=True, help="Available commands")

    
    subparsers.add_parser("list", help="List all inventory items")

    
    get_p = subparsers.add_parser("get", help="Get details of a specific item")
    get_p.add_argument("id", type=int, help="Item ID")

    
    add_p = subparsers.add_parser("add", help="Add a new item to inventory")
    add_p.add_argument("name", help="Product name")
    add_p.add_argument("-q", "--quantity", type=int, default=0, help="Quantity in stock")
    add_p.add_argument("-p", "--price", type=float, default=0.0, help="Price per unit")
    add_p.add_argument("-b", "--barcode", help="Barcode for OpenFoodFacts lookup (optional)")

    
    upd_p = subparsers.add_parser("update", help="Update quantity or price of an item")
    upd_p.add_argument("id", type=int, help="Item ID")
    upd_p.add_argument("-q", "--quantity", type=int, help="New quantity")
    upd_p.add_argument("-p", "--price", type=float, help="New price")

    
    del_p = subparsers.add_parser("delete", help="Delete an item")
    del_p.add_argument("id", type=int, help="Item ID")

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