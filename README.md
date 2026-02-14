# REST API with Flask — Inventory Management System

A Python inventory management system built with Flask. Employees can add, view, update, and delete inventory items through a REST API or interactive CLI. Product data is enriched via the [OpenFoodFacts](https://world.openfoodfacts.org/) external API.

---

## Tech Stack

- **Python 3.10+**
- **Flask** — REST API framework
- **Requests** — HTTP calls to OpenFoodFacts
- **unittest + unittest.mock** — Testing suite

---

## Project Structure

```
rest_api_with_flask/
├── app.py              # Flask app — all routes and request handling
├── database.py         # In-memory inventory array (OpenFoodFacts format)
├── external_api.py     # OpenFoodFacts API integration
├── cli.py              # Interactive CLI tool
├── tests/
│   ├── __init__.py
│   └── test_app.py     # 29 unit tests
├── requirements.txt
└── README.md
```

---

## Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/shobinn24/rest_api_with_flask.git
cd rest_api_with_flask
```

### 2. Create a Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## Running the Application

### Start the Flask Server
```bash
python app.py
```
Server runs at `http://127.0.0.1:5001`

> **Note for Mac users:** Port 5000 is used by AirPlay Receiver. This app runs on port 5001 to avoid the conflict. To use port 5000 instead, go to System Settings → General → AirDrop & Handoff → disable AirPlay Receiver, then change the port in `app.py` and `cli.py`.

### Launch the CLI (separate terminal)
```bash
python cli.py
```

---

## API Endpoints

All responses use this format:
```json
{ "success": true, "data": { ... } }
{ "success": false, "error": "..." }
```

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/inventory` | Fetch all items (optional `?category=` filter) |
| GET | `/inventory/<id>` | Fetch single item by ID |
| POST | `/inventory` | Add new item |
| PATCH | `/inventory/<id>` | Partially update an item |
| DELETE | `/inventory/<id>` | Remove an item |
| GET | `/api/search/barcode/<barcode>` | Preview product from OpenFoodFacts |
| GET | `/api/search/name/<n>` | Search OpenFoodFacts by keyword |
| POST | `/api/import/<barcode>` | Import from OpenFoodFacts into inventory |

### Example Requests

**Get all inventory:**
```bash
curl http://127.0.0.1:5001/inventory
```

**Get single item:**
```bash
curl http://127.0.0.1:5001/inventory/1
```

**Add new item:**
```bash
curl -X POST http://127.0.0.1:5001/inventory \
  -H "Content-Type: application/json" \
  -d '{"product_name": "Oat Milk", "brands": "Oatly", "stock": 30, "price": 5.99}'
```

**Update stock and price:**
```bash
curl -X PATCH http://127.0.0.1:5001/inventory/1 \
  -H "Content-Type: application/json" \
  -d '{"stock": 100, "price": 3.99}'
```

**Delete item:**
```bash
curl -X DELETE http://127.0.0.1:5001/inventory/1
```

**Search OpenFoodFacts by barcode:**
```bash
curl http://127.0.0.1:5001/api/search/barcode/0049000042566
```

**Import from OpenFoodFacts:**
```bash
curl -X POST http://127.0.0.1:5001/api/import/0049000042566 \
  -H "Content-Type: application/json" \
  -d '{"stock": 50, "price": 1.99}'
```

---

## CLI Usage

Run `python cli.py` with the Flask server already running.

```
  === INVENTORY MANAGEMENT SYSTEM ===

  1. View all inventory
  2. View item by ID
  3. Add new item (manual)
  4. Update item stock or price
  5. Delete item
  6. Search OpenFoodFacts by barcode
  7. Search OpenFoodFacts by name
  8. Import product from OpenFoodFacts
  9. Exit
```

---

## Running Tests

```bash
python -m unittest tests/test_app.py -v
```

29 tests across 7 test classes. All external API calls are mocked with `unittest.mock` so tests run fully offline.

| Test Class | What It Covers |
|---|---|
| `TestGetAll` | GET all items, category filter, empty inventory |
| `TestGetOne` | GET by ID, 404 handling |
| `TestPost` | Create item, validation errors |
| `TestPatch` | Update fields, immutable ID, error cases |
| `TestDelete` | Remove item, 404 after delete |
| `TestExternalBarcode` | Mocked barcode lookup, error handling |
| `TestExternalSearch` | Mocked name search, empty result filtering |
| `TestImport` | Mocked import, missing field validation |

---

## Git Workflow

```bash
# Feature branch workflow
git checkout -b feature/your-feature-name
git add .
git commit -m "feat: description of change"
git push origin feature/your-feature-name

# After PR is merged
git checkout main
git pull origin main
git branch -d feature/your-feature-name
```
