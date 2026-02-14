# external_api.py — OpenFoodFacts API integration

import requests

BASE_URL = "https://world.openfoodfacts.org"
HEADERS = {"User-Agent": "InventoryManagementSystem/1.0 (student-project@example.com)"}
FIELDS = "product_name,brands,quantity,categories,ingredients_text,nutriments,allergens,nutriscore_grade,nova_group,code"

def _parse(raw):
    # Normalize raw OpenFoodFacts product dict into our internal format
    return {
        "barcode":          raw.get("code", ""),
        "product_name":     raw.get("product_name", "Unknown"),
        "brands":           raw.get("brands", ""),
        "quantity":         raw.get("quantity", ""),
        "categories":       raw.get("categories", ""),
        "ingredients_text": raw.get("ingredients_text", ""),
        "nutriments":       raw.get("nutriments", {}),
        "allergens":        raw.get("allergens", "none"),
        "nutriscore_grade": raw.get("nutriscore_grade", "unknown"),
        "nova_group":       raw.get("nova_group", None),
    }

def fetch_by_barcode(barcode):
    # Fetch a single product by EAN barcode. Returns dict or None on failure.
    try:
        res = requests.get(f"{BASE_URL}/api/v2/product/{barcode}.json",
                           headers=HEADERS, params={"fields": FIELDS}, timeout=8)
        res.raise_for_status()
        data = res.json()
        return _parse(data["product"]) if data.get("status") == 1 else None
    except requests.exceptions.Timeout:
        print(f"[API ERROR] Request timed out for barcode: {barcode}")
        return None
    except requests.exceptions.ConnectionError:
        print("[API ERROR] Could not connect to OpenFoodFacts. Check your internet connection.")
        return None
    except Exception as e:
        print(f"[API ERROR] {e}")
        return None

def fetch_by_name(name, max_results=5):
    # Search products by name keyword. Returns list of dicts (empty on failure).
    try:
        res = requests.get(f"{BASE_URL}/cgi/search.pl", headers=HEADERS, timeout=8,
                           params={"search_terms": name, "search_simple": 1,
                                   "action": "process", "json": 1,
                                   "fields": FIELDS, "page_size": max_results})
        res.raise_for_status()
        products = res.json().get("products", [])
        return [_parse(p) for p in products if p.get("product_name")]
    except requests.exceptions.ConnectionError:
        print("[API ERROR] Could not connect to OpenFoodFacts.")
        return []
    except Exception as e:
        print(f"[API ERROR] {e}")
        return []
