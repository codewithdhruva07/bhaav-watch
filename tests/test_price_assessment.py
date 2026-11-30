from database.db import (
    initialize_database,
    add_purchase,
    add_price_assessment,
    get_all_price_assessments,
    get_assessment_by_purchase
)

from datetime import datetime

initialize_database()

# Create a test purchase
purchase_id = "P_PRICE_" + datetime.now().strftime("%Y%m%d%H%M%S%f")

purchase = {
    "purchase_id": purchase_id,
    "item_name": "Sugar",
    "canonical_item": "sugar",
    "supplier_name": "Price Test Supplier",
    "quantity": 10,
    "unit": "kg",
    "total_amount": 500,
    "unit_price": 50,
    "purchase_date": "2026-11-29",
    "source_type": "manual",
    "language": "en"
}

add_purchase(purchase)

print("Purchase created successfully!")

# Create price assessment
assessment = {
    "purchase_id": purchase_id,
    "reference_price": 45,
    "price_difference": 5,
    "percentage_difference": 11.11,
    "verdict": "Above Market Price",
    "suggestion": "Compare prices with other suppliers."
}

# Test saving assessment
add_price_assessment(assessment)

print("Price assessment saved successfully!")

# Test retrieving all assessments
all_assessments = get_all_price_assessments()

print("\nAll Price Assessments:")
for record in all_assessments:
    print(record)

# Test retrieving by purchase ID
specific_assessment = get_assessment_by_purchase(purchase_id)

assert len(specific_assessment) == 1

print("\nAssessment retrieval by purchase ID working!")

print("\nAll price assessment tests passed successfully!")