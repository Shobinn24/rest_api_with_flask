# app.py — Flask REST API for Inventory Management System
#
# Routes:
#   GET    /inventory                    → fetch all items (optional ?category= filter)
#   GET    /inventory/<id>               → fetch single item
#   POST   /inventory                    → add new item (requires product_name, stock, price)
#   PATCH  /inventory/<id>               → partial update (only sent fields change)
#   DELETE /inventory/<id>               → remove item
#   GET    /api/search/barcode/<barcode> → preview product from OpenFoodFacts
#   GET    /api/search/name/<name>       → search OpenFoodFacts by keyword
#   POST   /api/import/<barcode>         → fetch from OpenFoodFacts + add to inventory

from flask import Flask, request, jsonify
from database import inventory, get_next_id
from external_api import fetch_by_barcode, fetch_by_name

app = Flask(__name__)

# --- Helpers ---

def find_item(item_id):
    return next((i for i in inventory if i["id"] == item_id), None)

def ok(data, status=200):
    return jsonify({"success": True, "data": data}), status

def err(msg, status=400):
    return jsonify({"success": False, "error": msg}), status


# --- Inventory CRUD ---

@app.route("/inventory", methods=["GET"])
def get_all():
    category = request.args.get("category", "").lower()
    items = [i for i in inventory if category in i.get("categories", "").lower()] if category else inventory
    return ok(items)

@app.route("/inventory/<int:item_id>", methods=["GET"])
def get_one(item_id):
    item = find_item(item_id)
    return ok(item) if item else err(f"Item {item_id} not found.", 404)

@app.route("/inventory", methods=["POST"])
def add_item():
    body = request.get_json()
    if not body:
        return err("Request body must be JSON.")
    missing = [f for f in ["product_name", "stock", "price"] if f not in body]
    if missing:
        return err(f"Missing required fields: {', '.join(missing)}")
    if body["stock"] < 0 or body["price"] < 0:
        return err("'stock' and 'price' must be non-negative.")

    new_item = {
        "id":               get_next_id(),
        "barcode":          body.get("barcode", ""),
        "product_name":     body["product_name"],
        "brands":           body.get("brands", ""),
        "quantity":         body.get("quantity", ""),
        "categories":       body.get("categories", ""),
        "ingredients_text": body.get("ingredients_text", ""),
        "nutriments":       body.get("nutriments", {}),
        "allergens":        body.get("allergens", "none"),
        "nutriscore_grade": body.get("nutriscore_grade", "unknown"),
        "nova_group":       body.get("nova_group", None),
        "stock":            int(body["stock"]),
        "price":            float(body["price"]),
    }
    inventory.append(new_item)
    return ok(new_item, 201)

@app.route("/inventory/<int:item_id>", methods=["PATCH"])
def update_item(item_id):
    item = find_item(item_id)
    if not item:
        return err(f"Item {item_id} not found.", 404)
    body = request.get_json()
    if not body:
        return err("Request body must be JSON with at least one field.")
    body.pop("id", None)  # ID is immutable
    if "stock" in body and body["stock"] < 0:
        return err("'stock' must be non-negative.")
    if "price" in body and body["price"] < 0:
        return err("'price' must be non-negative.")
    item.update(body)
    return ok(item)

@app.route("/inventory/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    item = find_item(item_id)
    if not item:
        return err(f"Item {item_id} not found.", 404)
    inventory.remove(item)
    return ok({"message": f"'{item['product_name']}' (ID: {item_id}) deleted."})


# --- External API Routes ---

@app.route("/api/search/barcode/<barcode>", methods=["GET"])
def search_barcode(barcode):
    product = fetch_by_barcode(barcode)
    return ok(product) if product else err(f"Barcode '{barcode}' not found.", 404)

@app.route("/api/search/name/<name>", methods=["GET"])
def search_name(name):
    max_results = request.args.get("max_results", 5, type=int)
    products = fetch_by_name(name, max_results)
    return ok(products) if products else err(f"No products found for '{name}'.", 404)

@app.route("/api/import/<barcode>", methods=["POST"])
def import_product(barcode):
    body = request.get_json() or {}
    if "stock" not in body or "price" not in body:
        return err("'stock' and 'price' are required.")
    if body["stock"] < 0 or body["price"] < 0:
        return err("'stock' and 'price' must be non-negative.")
    product = fetch_by_barcode(barcode)
    if not product:
        return err(f"Barcode '{barcode}' not found on OpenFoodFacts.", 404)
    new_item = {"id": get_next_id(), **product, "stock": int(body["stock"]), "price": float(body["price"])}
    inventory.append(new_item)
    return ok(new_item, 201)


if __name__ == "__main__":
    print("Starting Inventory API on http://127.0.0.1:5001")
    app.run(debug=True, port=5001)
