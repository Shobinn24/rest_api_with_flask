# tests/test_app.py — Unit tests for Inventory Management System
# Run with: python -m unittest tests/test_app.py -v

import sys, os, unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as flask_app
import database

# Shared fixture data — reset before each test
FIXTURES = [
    {"id": 1, "barcode": "111", "product_name": "Almond Milk", "brands": "Silk",
     "quantity": "1L", "categories": "Beverages", "ingredients_text": "Water, almonds",
     "nutriments": {}, "allergens": "nuts", "nutriscore_grade": "a", "nova_group": 3,
     "stock": 45, "price": 4.99},
    {"id": 2, "barcode": "222", "product_name": "Granola Bar", "brands": "Kind",
     "quantity": "40g", "categories": "Snacks", "ingredients_text": "Oats, honey",
     "nutriments": {}, "allergens": "nuts", "nutriscore_grade": "b", "nova_group": 3,
     "stock": 20, "price": 2.49},
    {"id": 3, "barcode": "333", "product_name": "Greek Yogurt", "brands": "Fage",
     "quantity": "500g", "categories": "Dairy", "ingredients_text": "Milk, cultures",
     "nutriments": {}, "allergens": "milk", "nutriscore_grade": "a", "nova_group": 1,
     "stock": 30, "price": 6.99},
]

class TestBase(unittest.TestCase):
    def setUp(self):
        flask_app.app.config["TESTING"] = True
        self.client = flask_app.app.test_client()
        database.inventory.clear()
        database.inventory.extend([dict(f) for f in FIXTURES])
        database.next_id = 4


# ── GET /inventory ──────────────────────────────────────────────────────────

class TestGetAll(TestBase):
    def test_returns_all_items(self):
        res = self.client.get("/inventory")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.get_json()["data"]), 3)

    def test_category_filter(self):
        res = self.client.get("/inventory?category=dairy")
        data = res.get_json()["data"]
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["product_name"], "Greek Yogurt")

    def test_empty_inventory(self):
        database.inventory.clear()
        res = self.client.get("/inventory")
        self.assertEqual(res.get_json()["data"], [])


# ── GET /inventory/<id> ──────────────────────────────────────────────────────

class TestGetOne(TestBase):
    def test_returns_correct_item(self):
        res = self.client.get("/inventory/1")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["data"]["product_name"], "Almond Milk")

    def test_not_found_returns_404(self):
        res = self.client.get("/inventory/999")
        self.assertEqual(res.status_code, 404)
        self.assertFalse(res.get_json()["success"])


# ── POST /inventory ──────────────────────────────────────────────────────────

class TestPost(TestBase):
    def _payload(self, **kw):
        base = {"product_name": "Test Item", "stock": 10, "price": 1.99}
        return {**base, **kw}

    def test_creates_item_returns_201(self):
        res = self.client.post("/inventory", json=self._payload())
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.get_json()["data"]["product_name"], "Test Item")

    def test_assigns_unique_id(self):
        r1 = self.client.post("/inventory", json=self._payload())
        r2 = self.client.post("/inventory", json=self._payload())
        self.assertNotEqual(r1.get_json()["data"]["id"], r2.get_json()["data"]["id"])

    def test_missing_required_field_returns_400(self):
        res = self.client.post("/inventory", json={"stock": 10, "price": 1.99})
        self.assertEqual(res.status_code, 400)

    def test_negative_stock_returns_400(self):
        res = self.client.post("/inventory", json=self._payload(stock=-1))
        self.assertEqual(res.status_code, 400)

    def test_negative_price_returns_400(self):
        res = self.client.post("/inventory", json=self._payload(price=-5.0))
        self.assertEqual(res.status_code, 400)


# ── PATCH /inventory/<id> ────────────────────────────────────────────────────

class TestPatch(TestBase):
    def test_updates_stock(self):
        self.client.patch("/inventory/1", json={"stock": 99})
        self.assertEqual(database.inventory[0]["stock"], 99)

    def test_updates_price(self):
        self.client.patch("/inventory/1", json={"price": 9.99})
        self.assertEqual(database.inventory[0]["price"], 9.99)

    def test_id_is_immutable(self):
        self.client.patch("/inventory/1", json={"id": 999, "stock": 5})
        self.assertEqual(database.inventory[0]["id"], 1)

    def test_not_found_returns_404(self):
        res = self.client.patch("/inventory/999", json={"stock": 5})
        self.assertEqual(res.status_code, 404)

    def test_negative_value_returns_400(self):
        res = self.client.patch("/inventory/1", json={"stock": -1})
        self.assertEqual(res.status_code, 400)


# ── DELETE /inventory/<id> ────────────────────────────────────────────────────

class TestDelete(TestBase):
    def test_removes_item(self):
        self.client.delete("/inventory/1")
        ids = [i["id"] for i in database.inventory]
        self.assertNotIn(1, ids)

    def test_returns_confirmation(self):
        res = self.client.delete("/inventory/1")
        self.assertIn("message", res.get_json()["data"])

    def test_not_found_returns_404(self):
        res = self.client.delete("/inventory/999")
        self.assertEqual(res.status_code, 404)

    def test_get_after_delete_returns_404(self):
        self.client.delete("/inventory/2")
        res = self.client.get("/inventory/2")
        self.assertEqual(res.status_code, 404)


# ── External API — fetch_by_barcode (mocked) ─────────────────────────────────

class TestExternalBarcode(TestBase):
    MOCK = {"code": "111", "product_name": "Almond Milk", "brands": "Silk",
            "quantity": "1L", "categories": "Beverages", "ingredients_text": "Water",
            "nutriments": {}, "allergens": "nuts", "nutriscore_grade": "a", "nova_group": 3}

    @patch("external_api.requests.get")
    def test_found_returns_product(self, mock_get):
        from external_api import fetch_by_barcode
        mock_get.return_value = MagicMock(status_code=200,
                                          json=lambda: {"status": 1, "product": self.MOCK})
        result = fetch_by_barcode("111")
        self.assertIsNotNone(result)
        if result is not None:
            self.assertEqual(result["product_name"], "Almond Milk")

    @patch("external_api.requests.get")
    def test_not_found_returns_none(self, mock_get):
        from external_api import fetch_by_barcode
        mock_get.return_value = MagicMock(status_code=200, json=lambda: {"status": 0})
        self.assertIsNone(fetch_by_barcode("000"))

    @patch("external_api.requests.get")
    def test_connection_error_returns_none(self, mock_get):
        from external_api import fetch_by_barcode
        import requests as req
        mock_get.side_effect = req.exceptions.ConnectionError()
        self.assertIsNone(fetch_by_barcode("111"))


# ── External API — fetch_by_name (mocked) ────────────────────────────────────

class TestExternalSearch(TestBase):
    @patch("external_api.requests.get")
    def test_returns_list(self, mock_get):
        from external_api import fetch_by_name
        mock_get.return_value = MagicMock(status_code=200, json=lambda: {
            "products": [{"code": "1", "product_name": "Oat Milk", "brands": "Oatly"}]
        })
        results = fetch_by_name("oat milk")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["product_name"], "Oat Milk")

    @patch("external_api.requests.get")
    def test_empty_results_returns_empty_list(self, mock_get):
        from external_api import fetch_by_name
        mock_get.return_value = MagicMock(status_code=200, json=lambda: {"products": []})
        self.assertEqual(fetch_by_name("xyznothing"), [])

    @patch("external_api.requests.get")
    def test_filters_nameless_products(self, mock_get):
        from external_api import fetch_by_name
        mock_get.return_value = MagicMock(status_code=200, json=lambda: {
            "products": [{"code": "1", "product_name": "Real"}, {"code": "2"}]
        })
        results = fetch_by_name("test")
        self.assertEqual(len(results), 1)


# ── POST /api/import/<barcode> (mocked) ──────────────────────────────────────

class TestImport(TestBase):
    MOCK_PRODUCT = {"barcode": "111", "product_name": "Almond Milk", "brands": "Silk",
                    "quantity": "1L", "categories": "Beverages", "ingredients_text": "Water",
                    "nutriments": {}, "allergens": "nuts", "nutriscore_grade": "a", "nova_group": 3}

    @patch("app.fetch_by_barcode")
    def test_import_success_returns_201(self, mock_fetch):
        mock_fetch.return_value = self.MOCK_PRODUCT
        res = self.client.post("/api/import/111", json={"stock": 10, "price": 4.99})
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.get_json()["data"]["product_name"], "Almond Milk")

    @patch("app.fetch_by_barcode")
    def test_import_adds_to_inventory(self, mock_fetch):
        mock_fetch.return_value = self.MOCK_PRODUCT
        count_before = len(database.inventory)
        self.client.post("/api/import/111", json={"stock": 5, "price": 4.99})
        self.assertEqual(len(database.inventory), count_before + 1)

    @patch("app.fetch_by_barcode")
    def test_barcode_not_found_returns_404(self, mock_fetch):
        mock_fetch.return_value = None
        res = self.client.post("/api/import/000", json={"stock": 5, "price": 1.99})
        self.assertEqual(res.status_code, 404)

    @patch("app.fetch_by_barcode")
    def test_missing_stock_or_price_returns_400(self, mock_fetch):
        mock_fetch.return_value = self.MOCK_PRODUCT
        res = self.client.post("/api/import/111", json={"price": 4.99})  # no stock
        self.assertEqual(res.status_code, 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
