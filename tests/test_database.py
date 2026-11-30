from database.db import initialize_database, add_purchase, get_all_purchases
from datetime import datetime

# Initialize database
initialize_database()

# Create sample purchase
purchase = {
    "purchase_id": "P_TEST_" + datetime.now().strftime("%Y%m%d%H%M%S"),
    "item_name": "Cooking Oil",
    "canonical_item": "cooking_oil",
    "supplier_name": "Ramesh Traders",
    "quantity": 10,
    "unit": "litre",
    "total_amount": 1500,
    "unit_price": 150,
    "purchase_date": "2026-11-29",
    "source_type": "manual",
    "language": "en"
}

# Insert purchase into database
add_purchase(purchase)

print("Purchase saved successfully!")

# Retrieve purchase records
records = get_all_purchases()

print("\nPurchase Records:")

for record in records:
    print(record)