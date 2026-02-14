# database.py — In-memory inventory array (mirrors OpenFoodFacts format)

inventory = [
    {
        "id": 1, "barcode": "0094922002419", "product_name": "Organic Almond Milk",
        "brands": "Silk", "quantity": "1.89L", "categories": "Plant-based milks, Beverages",
        "ingredients_text": "Filtered water, almonds, cane sugar, sea salt",
        "nutriments": {"energy_kcal_100g": 30, "proteins_100g": 1.0, "fat_100g": 2.5},
        "allergens": "tree nuts", "nutriscore_grade": "a", "nova_group": 3,
        "stock": 45, "price": 4.99,
    },
    {
        "id": 2, "barcode": "0038000138416", "product_name": "Frosted Mini-Wheats",
        "brands": "Kellogg's", "quantity": "567g", "categories": "Breakfast cereals",
        "ingredients_text": "Whole grain wheat, sugar, gelatin, BHT",
        "nutriments": {"energy_kcal_100g": 352, "proteins_100g": 9.0, "fat_100g": 1.8},
        "allergens": "gluten, wheat", "nutriscore_grade": "c", "nova_group": 4,
        "stock": 28, "price": 5.49,
    },
    {
        "id": 3, "barcode": "0085239012376", "product_name": "Chickpea Pasta",
        "brands": "Banza", "quantity": "227g", "categories": "Pastas",
        "ingredients_text": "Chickpeas, tapioca, pea starch, xanthan gum",
        "nutriments": {"energy_kcal_100g": 354, "proteins_100g": 22.0, "fat_100g": 5.3},
        "allergens": "none", "nutriscore_grade": "b", "nova_group": 2,
        "stock": 60, "price": 3.29,
    },
    {
        "id": 4, "barcode": "0021130126026", "product_name": "Greek Yogurt Plain",
        "brands": "Fage", "quantity": "907g", "categories": "Dairy, Yogurts",
        "ingredients_text": "Pasteurized skimmed milk, live active yogurt cultures",
        "nutriments": {"energy_kcal_100g": 97, "proteins_100g": 9.9, "fat_100g": 5.0},
        "allergens": "milk", "nutriscore_grade": "a", "nova_group": 1,
        "stock": 33, "price": 7.99,
    },
    {
        "id": 5, "barcode": "0049000042566", "product_name": "Coca-Cola Classic",
        "brands": "Coca-Cola", "quantity": "355mL", "categories": "Sodas, Cola",
        "ingredients_text": "Carbonated water, high fructose corn syrup, caramel color, caffeine",
        "nutriments": {"energy_kcal_100g": 41, "proteins_100g": 0, "fat_100g": 0},
        "allergens": "none", "nutriscore_grade": "e", "nova_group": 4,
        "stock": 120, "price": 1.99,
    },
]

next_id = len(inventory) + 1

def get_next_id():
    global next_id
    current = next_id
    next_id += 1
    return current
