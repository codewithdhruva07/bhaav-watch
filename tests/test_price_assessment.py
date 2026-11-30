import pytest
import database.db as db


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_price_assessment.db"
    monkeypatch.setattr(db, "DB_PATH", str(db_path))
    db.initialize_database()

    purchase = {
        "purchase_id": "PRICE001",
        "item_name": "Sugar",
        "canonical_item": "sugar",
        "supplier_name": "Price Test Supplier",
        "quantity": 10,
        "unit": "kg",
        "total_amount": 500,
        "unit_price": 50,
        "purchase_date": "2026-11-29",
        "source_type": "manual",
        "language": "en",
    }

    db.add_purchase(purchase)
    return db


def test_save_price_assessment(test_db):
    assessment = {
        "purchase_id": "PRICE001",
        "reference_price": 45,
        "price_difference": 5,
        "percentage_difference": 11.11,
        "verdict": "Above Market Price",
        "suggestion": "Compare prices with other suppliers.",
    }

    test_db.add_price_assessment(assessment)

    records = test_db.get_assessment_by_purchase("PRICE001")

    assert len(records) == 1
    assert records[0][1] == "PRICE001"
    assert records[0][2] == 45


def test_retrieve_all_price_assessments(test_db):
    assessment = {
        "purchase_id": "PRICE001",
        "reference_price": 45,
        "price_difference": 5,
        "percentage_difference": 11.11,
        "verdict": "Above Market Price",
        "suggestion": "Compare prices with other suppliers.",
    }

    test_db.add_price_assessment(assessment)

    records = test_db.get_all_price_assessments()

    assert any(row[1] == "PRICE001" for row in records)


def test_assessment_retrieval_for_unknown_purchase(test_db):
    records = test_db.get_assessment_by_purchase("UNKNOWN")

    assert records == []


def test_assessment_requires_existing_purchase(test_db):
    assessment = {
        "purchase_id": "DOES_NOT_EXIST",
        "reference_price": 45,
        "price_difference": 5,
        "percentage_difference": 11.11,
        "verdict": "Above Market Price",
        "suggestion": "Compare prices.",
    }

    with pytest.raises(Exception):
        test_db.add_price_assessment(assessment)