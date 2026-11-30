
import csv
from pathlib import Path
from typing import Optional

from database.db import get_connection


def calculate_unit_price(quantity: float, total_amount: float) -> float:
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
    return round(purchase_price - reference_price, 2)


def calculate_percentage_difference(
    purchase_price: float,
    reference_price: float
) -> Optional[float]:
    if reference_price <= 0:
        return None

    difference = purchase_price - reference_price
    return round((difference / reference_price) * 100, 2)


def classify_price(
    purchase_price: float,
    reference_price: Optional[float],
    tolerance: float = 5.0
) -> str:
    if reference_price is None or reference_price <= 0:
        return "Insufficient data"

    percentage = calculate_percentage_difference(
        purchase_price, reference_price
    )

    if percentage is None:
        return "Insufficient data"
    if percentage < -tolerance:
        return "Below reference price"
    if percentage > tolerance:
        return "Above reference price"

    return "Within reference range"


def _get_market_reference(item_name: str, unit: str = ""):
    """Return a matching reference record from the market CSV."""
    csv_path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "market_prices.csv"
    )

    if not csv_path.exists():
        return None

    normalized_item = " ".join(item_name.strip().casefold().split())
    normalized_unit = unit.strip().casefold()

    try:
        with open(csv_path, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            for row in reader:
                row_item = " ".join(
                    row.get("canonical_item", "").strip().casefold().split()
                )
                row_unit = row.get("unit", "").strip().casefold()

                if row_item != normalized_item:
                    continue

                if normalized_unit and row_unit != normalized_unit:
                    continue

                try:
                    price = float(row["reference_price"])
                except (ValueError, TypeError, KeyError):
                    continue

                if price <= 0:
                    continue

                return {
                    "price": price,
                    "unit": row_unit,
                    "source": row.get("source", "CSV reference"),
                    "updated_date": row.get("updated_date", "")
                }

    except (OSError, csv.Error):
        return None

    return None


def get_reference_price(item_name: str, unit: str = ""):
    """Return a matching market reference price, if available."""
    record = _get_market_reference(item_name, unit)
    return record["price"] if record else None


def get_historical_reference_price(item_name: str, unit: str):
    """
    Calculate the average of previously recorded purchases
    for the same product and unit.
    """
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT AVG(unit_price), COUNT(*)
            FROM purchases
            WHERE LOWER(TRIM(item_name)) = LOWER(TRIM(?))
              AND LOWER(TRIM(unit)) = LOWER(TRIM(?))
              AND unit_price > 0
            """,
            (item_name, unit)
        )

        average, count = cursor.fetchone()

        if average is None or count == 0:
            return None

        return {
            "price": round(float(average), 2),
            "count": int(count),
            "source": "Historical purchase average"
        }

    finally:
        connection.close()


def analyze_purchase(
    item_name: str,
    purchase_price: float,
    unit: str = "",
    reference_price_override: Optional[float] = None
) -> dict:
    """
    Analyse any product name.

    Reference priority:
    1. User-provided reference price.
    2. Matching market CSV reference.
    3. Historical average from the purchase database.
    """

    item_name = item_name.strip()
    unit = unit.strip()

    if not item_name:
        raise ValueError("Product name cannot be empty.")

    if purchase_price < 0:
        raise ValueError("Purchase price cannot be negative.")

    reference_price = None
    reference_source = None

    if reference_price_override is not None:
        if reference_price_override > 0:
            reference_price = round(float(reference_price_override), 2)
            reference_source = "User-provided reference"

    if reference_price is None:
        market_record = _get_market_reference(item_name, unit)

        if market_record:
            reference_price = market_record["price"]
            reference_source = (
                f"Demo market data: {market_record['source']}"
            )

    if reference_price is None and unit:
        historical_record = get_historical_reference_price(
            item_name, unit
        )

        if historical_record:
            reference_price = historical_record["price"]
            reference_source = (
                f"Historical purchase average "
                f"({historical_record['count']} records)"
            )

    if reference_price is None:
        return {
            "item": item_name,
            "unit": unit,
            "purchase_price": round(float(purchase_price), 2),
            "reference_price": None,
            "reference_source": None,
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
        "unit": unit,
        "purchase_price": round(float(purchase_price), 2),
        "reference_price": reference_price,
        "reference_source": reference_source,
        "difference": difference,
        "percentage": percentage,
        "verdict": verdict
    }
