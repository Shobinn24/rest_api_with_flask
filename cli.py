# cli.py — CLI interface for Inventory Management System
# Requires the Flask server to be running: python app.py

import sys
import requests
import json

BASE_URL = "http://127.0.0.1:5001"
HDR = {"Content-Type": "application/json"}

# --- API helpers ---

def get(path):
    try:
        return requests.get(f"{BASE_URL}{path}", headers=HDR, timeout=5).json()
    except requests.exceptions.ConnectionError:
        print("\n  ✗ Cannot connect. Is the Flask server running? (python app.py)")
        return None

def post(path, data):
    try:
        return requests.post(f"{BASE_URL}{path}", headers=HDR, data=json.dumps(data), timeout=5).json()
    except requests.exceptions.ConnectionError:
        print("\n  ✗ Cannot connect. Is the Flask server running?")
        return None

def patch(path, data):
    try:
        return requests.patch(f"{BASE_URL}{path}", headers=HDR, data=json.dumps(data), timeout=5).json()
    except requests.exceptions.ConnectionError:
        print("\n  ✗ Cannot connect. Is the Flask server running?")
        return None

def delete(path):
    try:
        return requests.delete(f"{BASE_URL}{path}", headers=HDR, timeout=5).json()
    except requests.exceptions.ConnectionError:
        print("\n  ✗ Cannot connect. Is the Flask server running?")
        return None

# --- Input helpers ---

def ask(prompt, required=True):
    while True:
        val = input(f"  {prompt}: ").strip()
        if val or not required:
            return val
        print("  ✗ Required field.")

def ask_num(prompt, kind=float):
    while True:
        try:
            val = kind(input(f"  {prompt}: ").strip())
            if val < 0:
                raise ValueError
            return val
        except ValueError:
            print(f"  ✗ Enter a valid non-negative {'integer' if kind is int else 'number'}.")

# --- Display helpers ---

def show_item(item):
    print(f"""
  ID: {item['id']}  |  {item['product_name']}  ({item.get('brands','')})
  Barcode: {item.get('barcode','N/A')}  |  Size: {item.get('quantity','N/A')}
  Category: {item.get('categories','N/A')}
  Allergens: {item.get('allergens','N/A')}  |  Nutri-Score: {item.get('nutriscore_grade','?').upper()}
  Stock: {item['stock']} units  |  Price: ${item['price']:.2f}""")

# --- Menu actions ---

def view_all():
    res = get("/inventory")
    if res and res.get("success"):
        items = res["data"]
        if not items:
            print("  No items in inventory.")
            return
        print(f"\n  {'ID':<4} {'Product':<30} {'Stock':>6}  {'Price':>7}")
        print("  " + "-" * 50)
        for i in items:
            print(f"  [{i['id']:<3}] {i['product_name']:<30} {i['stock']:>6}  ${i['price']:>6.2f}")
        print(f"\n  Total: {len(items)} items")
    else:
        print(f"  ✗ {res.get('error') if res else 'Error'}")

def view_one():
    item_id = ask_num("Enter item ID", int)
    res = get(f"/inventory/{item_id}")
    if res and res.get("success"):
        show_item(res["data"])
    else:
        print(f"  ✗ {res.get('error') if res else 'Error'}")

def add_item():
    print("  (* = required)\n")
    payload = {
        "product_name": ask("Product name *"),
        "brands":       ask("Brand", required=False),
        "barcode":      ask("Barcode", required=False),
        "quantity":     ask("Package size e.g. 500g", required=False),
        "categories":   ask("Categories", required=False),
        "allergens":    ask("Allergens", required=False) or "none",
        "stock":        ask_num("Initial stock *", int),
        "price":        ask_num("Unit price (USD) *"),
    }
    res = post("/inventory", payload)
    if res and res.get("success"):
        print(f"\n  ✓ Added! ID: {res['data']['id']}")
        show_item(res["data"])
    else:
        print(f"  ✗ {res.get('error') if res else 'Error'}")

def update_item():
    item_id = ask_num("Enter item ID to update", int)
    cur = get(f"/inventory/{item_id}")
    if not cur or not cur.get("success"):
        print(f"  ✗ {cur.get('error') if cur else 'Not found'}")
        return
    item = cur["data"]
    print(f"\n  Updating '{item['product_name']}' — current stock: {item['stock']}, price: ${item['price']:.2f}")
    print("  1. Stock only  2. Price only  3. Both")
    choice = ask_num("Choice (1-3)", int)
    payload = {}
    if choice in (1, 3):
        payload["stock"] = ask_num("New stock", int)
    if choice in (2, 3):
        payload["price"] = ask_num("New price (USD)")
    res = patch(f"/inventory/{item_id}", payload)
    if res and res.get("success"):
        print("  ✓ Updated!")
        show_item(res["data"])
    else:
        print(f"  ✗ {res.get('error') if res else 'Error'}")

def delete_item():
    item_id = ask_num("Enter item ID to delete", int)
    cur = get(f"/inventory/{item_id}")
    if not cur or not cur.get("success"):
        print(f"  ✗ {cur.get('error') if cur else 'Not found'}")
        return
    confirm = ask(f"Delete '{cur['data']['product_name']}'? (yes/no)")
    if confirm.lower() != "yes":
        print("  Cancelled.")
        return
    res = delete(f"/inventory/{item_id}")
    if res and res.get("success"):
        print(f"  ✓ {res['data']['message']}")
    else:
        print(f"  ✗ {res.get('error') if res else 'Error'}")

def search_barcode():
    barcode = ask("Enter barcode")
    res = get(f"/api/search/barcode/{barcode}")
    if res and res.get("success"):
        p = res["data"]
        print(f"\n  Found: {p['product_name']} ({p.get('brands','')})  Nutri-Score: {p.get('nutriscore_grade','?').upper()}")
        if ask("Add to inventory? (yes/no)", required=False).lower() == "yes":
            stock = ask_num("Stock quantity", int)
            price = ask_num("Unit price (USD)")
            ir = post(f"/api/import/{barcode}", {"stock": stock, "price": price})
            if ir and ir.get("success"):
                print(f"  ✓ Imported! ID: {ir['data']['id']}")
            else:
                print(f"  ✗ {ir.get('error') if ir else 'Error'}")
    else:
        print(f"  ✗ {res.get('error') if res else 'Error'}")

def search_name():
    name = ask("Enter product name/keyword")
    res = get(f"/api/search/name/{name}")
    if res and res.get("success"):
        for i, p in enumerate(res["data"], 1):
            print(f"  [{i}] {p['product_name']} ({p.get('brands','')})  barcode: {p.get('barcode','N/A')}")
        choice = ask("Enter number to import (or Enter to skip)", required=False)
        if choice.isdigit():
            idx = int(choice) - 1
            products = res["data"]
            if 0 <= idx < len(products):
                barcode = products[idx].get("barcode", "")
                if not barcode:
                    print("  ✗ No barcode available for this product.")
                    return
                stock = ask_num("Stock quantity", int)
                price = ask_num("Unit price (USD)")
                ir = post(f"/api/import/{barcode}", {"stock": stock, "price": price})
                if ir and ir.get("success"):
                    print(f"  ✓ Imported! ID: {ir['data']['id']}")
                else:
                    print(f"  ✗ {ir.get('error') if ir else 'Error'}")
    else:
        print(f"  ✗ {res.get('error') if res else 'Error'}")

def import_barcode():
    barcode = ask("Enter barcode to import")
    stock = ask_num("Stock quantity", int)
    price = ask_num("Unit price (USD)")
    res = post(f"/api/import/{barcode}", {"stock": stock, "price": price})
    if res and res.get("success"):
        print(f"  ✓ Imported! ID: {res['data']['id']}")
        show_item(res["data"])
    else:
        print(f"  ✗ {res.get('error') if res else 'Error'}")

# --- Main menu ---

MENU = [
    ("View all inventory",              view_all),
    ("View item by ID",                 view_one),
    ("Add new item (manual)",           add_item),
    ("Update item stock or price",      update_item),
    ("Delete item",                     delete_item),
    ("Search OpenFoodFacts by barcode", search_barcode),
    ("Search OpenFoodFacts by name",    search_name),
    ("Import product from OpenFoodFacts", import_barcode),
    ("Exit",                            None),
]

def main():
    print("\n  === INVENTORY MANAGEMENT SYSTEM ===")
    print("  Make sure Flask is running: python app.py\n")
    while True:
        for i, (label, _) in enumerate(MENU, 1):
            print(f"  {i}. {label}")
        choice = input("\n  Select (1-9): ").strip()
        if not choice.isdigit() or not (1 <= int(choice) <= len(MENU)):
            print("  ✗ Invalid choice.")
            continue
        label, action = MENU[int(choice) - 1]
        if action is None:
            print("  Goodbye!")
            sys.exit(0)
        print(f"\n  → {label}")
        action()
        input("\n  Press Enter to continue...")
        print()

if __name__ == "__main__":
    main()
