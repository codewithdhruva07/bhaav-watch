
import pytest

from backend.voice_processor import parse_purchase_transcript


def test_complete_purchase_transcript():
    result = parse_purchase_transcript(
        "I purchased 10 kg cooking oil from Ramesh Traders for 1500 rupees",
        "en",
    )

    assert result["item_name"] == "cooking oil"
    assert result["supplier_name"] == "Ramesh Traders"
    assert result["quantity"] == 10.0
    assert result["unit"] == "kg"
    assert result["total_amount"] == 1500.0
    assert result["missing_fields"] == []
    assert result["needs_review"] is True


def test_rupee_symbol_and_litres():
    result = parse_purchase_transcript(
        "Bought 5 litres sunflower oil from Kumar Stores for ₹900",
        "en",
    )

    assert result["item_name"] == "sunflower oil"
    assert result["supplier_name"] == "Kumar Stores"
    assert result["quantity"] == 5.0
    assert result["unit"] == "litre"
    assert result["total_amount"] == 900.0


def test_missing_supplier():
    result = parse_purchase_transcript(
        "Purchased 2 kg rice for 120 rupees",
        "en",
    )

    assert result["item_name"] == "rice"
    assert result["supplier_name"] is None
    assert result["total_amount"] == 120.0
    assert "supplier_name" in result["missing_fields"]
    assert result["needs_review"] is True


def test_packets_of_sugar():
    result = parse_purchase_transcript(
        "I bought 3 packets of sugar from ABC Traders for 180 rupees",
        "en",
    )

    assert result["item_name"] == "sugar"
    assert result["supplier_name"] == "ABC Traders"
    assert result["quantity"] == 3.0
    assert result["unit"] == "packet"
    assert result["total_amount"] == 180.0


def test_empty_transcript():
    result = parse_purchase_transcript("", "en")

    assert result["item_name"] is None
    assert result["quantity"] is None
    assert result["total_amount"] is None
    assert result["needs_review"] is True
    assert len(result["missing_fields"]) == 5
