from datetime import datetime

from database.db import (
    initialize_database,
    add_purchase,
    get_purchases_by_supplier,
    get_purchases_by_product,
    get_purchases_by_date,
    update_purchase
)

# Initialize database
initialize_database()

# Create a unique test purchase
purchase_id = "P_OPS_" + datetime.now().strftime("%Y%m%d%H%M%S%f")

purchase = {
    "purchase_id": purchase_id,
    "item_name": "Rice",
    "canonical_item": "rice",
    "supplier_name": "Test Supplier",
    "quantity": 5,
    "unit": "kg",
    "total_amount": 300,
    "unit_price": 60,
    "purchase_date": "2026-11-29",
    "source_type": "manual",
    "language": "en"
}

# Test 1: Add purchase
add_purchase(purchase)
print("1. Purchase added successfully!")

# Test 2: Search by supplier
supplier_records = get_purchases_by_supplier("Test Supplier")
assert any(record[0] == purchase_id for record in supplier_records)
print("2. Supplier search working!")

# Test 3: Search by product
product_records = get_purchases_by_product("Rice")
assert any(record[0] == purchase_id for record in product_records)
print("3. Product search working!")

# Test 4: Search by date
date_records = get_purchases_by_date(
    "2026-11-29",
    "2026-11-29"
)
assert any(record[0] == purchase_id for record in date_records)
print("4. Date filter working!")

# Test 5: Update purchase
update_purchase(
    purchase_id,
    {"total_amount": 350, "unit_price": 70}
)

updated_records = get_purchases_by_product("Rice")

updated_purchase = next(
    record for record in updated_records
    if record[0] == purchase_id
)

assert updated_purchase[5] == 350

print("5. Purchase update working!")

print("\nAll database operation tests passed successfully!")