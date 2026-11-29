
from typing import Optional


def calculate_unit_price(
    quantity: float,
    total_amount: float
) -> float:
    """Calculate the price per unit of a product."""

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")

    if total_amount < 0:
        raise ValueError("Total amount cannot be negative.")

    return round(total_amount / quantity, 2)


def calculate_price_difference(
    purchase_price: float,
    reference_price: float
) -> float:
    """Calculate how much the purchase price differs from reference."""

    return round(purchase_price - reference_price, 2)


def calculate_percentage_difference(
    purchase_price: float,
    reference_price: float
) -> Optional[float]:
    """Calculate percentage difference from reference price."""

    if reference_price <= 0:
        return None

    difference = purchase_price - reference_price

    percentage = (difference / reference_price) * 100

    return round(percentage, 2)


def classify_price(
    purchase_price: float,
    reference_price: Optional[float],
    tolerance: float = 5.0
) -> str:
    """Classify the purchase price against a reference price."""

    if reference_price is None or reference_price <= 0:
        return "Insufficient data"

    percentage = calculate_percentage_difference(
        purchase_price,
        reference_price
    )

    if percentage is None:
        return "Insufficient data"

    if percentage < -tolerance:
        return "Below reference price"

    elif percentage > tolerance:
        return "Above reference price"

    else:
        return "Within reference range"

import csv
from pathlib import Path


def get_reference_price(item_name: str):
    """Find the market reference price for an item."""

    csv_path = (
        Path(__file__).parent.parent
        / "data"
        / "market_prices.csv"
    )

    with open(csv_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["canonical_item"].strip().lower() == item_name.strip().lower():
                return float(row["reference_price"])

    return None

def analyze_purchase(item_name: str, purchase_price: float) -> dict:
    """Compare a purchase price with the market reference price."""

    reference_price = get_reference_price(item_name)

    if reference_price is None:
        return {
            "item": item_name,
            "purchase_price": purchase_price,
            "reference_price": None,
            "difference": None,
            "percentage": None,
            "verdict": "Insufficient data"
        }

    difference = calculate_price_difference(
        purchase_price, reference_price
    )

    percentage = calculate_percentage_difference(
        purchase_price, reference_price
    )

    verdict = classify_price(
        purchase_price, reference_price
    )

    return {
        "item": item_name,
        "purchase_price": purchase_price,
        "reference_price": reference_price,
        "difference": difference,
        "percentage": percentage,
        "verdict": verdict
    }
