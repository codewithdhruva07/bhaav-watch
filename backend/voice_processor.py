
import re
from typing import Optional


UNIT_MAP = {
    "kg": "kg",
    "kgs": "kg",
    "kilogram": "kg",
    "kilograms": "kg",
    "gram": "gram",
    "grams": "gram",
    "g": "gram",
    "litre": "litre",
    "litres": "litre",
    "liter": "litre",
    "liters": "litre",
    "ml": "ml",
    "millilitre": "ml",
    "millilitres": "ml",
    "piece": "piece",
    "pieces": "piece",
    "packet": "packet",
    "packets": "packet",
    "box": "box",
    "boxes": "box",
    "dozen": "dozen",
    "quintal": "quintal",
    "quintals": "quintal",
}


def extract_quantity_and_unit(text: str):
    pattern = (
        r"\b(\d+(?:\.\d+)?)\s*"
        r"(kg|kgs|kilograms?|grams?|g|litres?|liters?|"
        r"ml|millilitres?|pieces?|packets?|boxes?|"
        r"dozens?|quintals?)\b"
    )

    match = re.search(pattern, text, re.IGNORECASE)

    if not match:
        return None, None, None

    quantity = float(match.group(1))
    original_unit = match.group(2).lower()
    unit = UNIT_MAP.get(original_unit, original_unit)

    return quantity, unit, match


def extract_supplier_name(text: str) -> Optional[str]:
    match = re.search(
        r"\bfrom\s+(.+?)(?=\s+\b(?:for|total|amount|cost)\b|$)",
        text,
        re.IGNORECASE,
    )

    if not match:
        return None

    supplier = match.group(1).strip(" ,.-")
    return supplier or None


def extract_total_amount(text: str) -> Optional[float]:
    patterns = [
        r"\b(?:for|total|amount|cost|bill)\s*(?:is|of)?\s*"
        r"(?:₹|rs\.?|rupees?|inr)?\s*([\d,]+(?:\.\d+)?)"
        r"\s*(?:rupees?|rs\.?)?\b",

        r"(?:₹|rs\.?|rupees?|inr)\s*([\d,]+(?:\.\d+)?)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            try:
                return float(match.group(1).replace(",", ""))
            except ValueError:
                continue

    return None


def extract_item_name(
    text: str,
    quantity_match=None,
) -> Optional[str]:

    item_text = text

    # Remove the quantity using its original transcript positions.
    if quantity_match:
        item_text = (
            item_text[:quantity_match.start()]
            + " "
            + item_text[quantity_match.end():]
        )

    # Remove introductory purchase phrases.
    item_text = re.sub(
        r"^\s*(?:i\s+)?(?:purchased|bought|purchase|buy|got)\s+",
        "",
        item_text,
        flags=re.IGNORECASE,
    )

    # Remove supplier information.
    item_text = re.sub(
        r"\bfrom\s+.+$",
        "",
        item_text,
        flags=re.IGNORECASE,
    )

    # Remove purchase amount.
    item_text = re.sub(
        r"\b(?:for|total|amount|cost|bill)\s*"
        r"(?:is|of)?\s*(?:₹|rs\.?|rupees?|inr)?\s*"
        r"[\d,]+(?:\.\d+)?\s*(?:rupees?|rs\.?)?",
        "",
        item_text,
        flags=re.IGNORECASE,
    )

    # Remove standalone currency expressions.
    item_text = re.sub(
        r"(?:₹|rs\.?|rupees?|inr)\s*[\d,]+(?:\.\d+)?",
        "",
        item_text,
        flags=re.IGNORECASE,
    )

    # Clean leftover connecting words and spaces.
    item_text = re.sub(
        r"^\s*of\s+",
        "",
        item_text,
        flags=re.IGNORECASE,
    )

    item_text = re.sub(r"\s+", " ", item_text)
    item_text = item_text.strip(" ,.-")

    return item_text or None


def parse_purchase_transcript(
    transcript: str,
    language: str = "en",
) -> dict:

    if not transcript or not transcript.strip():
        return {
            "transcript": transcript or "",
            "item_name": None,
            "supplier_name": None,
            "quantity": None,
            "unit": None,
            "total_amount": None,
            "language": language,
            "source_type": "voice",
            "needs_review": True,
            "missing_fields": [
                "item_name",
                "supplier_name",
                "quantity",
                "unit",
                "total_amount",
            ],
        }

    transcript = transcript.strip()

    quantity, unit, quantity_match = (
        extract_quantity_and_unit(transcript)
    )

    item_name = extract_item_name(
        transcript,
        quantity_match,
    )

    supplier_name = extract_supplier_name(transcript)

    total_amount = extract_total_amount(transcript)

    result = {
        "transcript": transcript,
        "item_name": item_name,
        "supplier_name": supplier_name,
        "quantity": quantity,
        "unit": unit,
        "total_amount": total_amount,
        "language": language,
        "source_type": "voice",
    }

    required_fields = [
        "item_name",
        "supplier_name",
        "quantity",
        "unit",
        "total_amount",
    ]

    missing_fields = [
        field
        for field in required_fields
        if result[field] is None
    ]

    result["missing_fields"] = missing_fields
    result["needs_review"] = bool(missing_fields) or True

    return result
