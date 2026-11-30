import pytest
import database.db as db


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_operations.db"
    monkeypatch.setattr(db, "DB_PATH", str(db_path))
    db.initialize_database()
    return db


def create_purchase(purchase_id="OPS001"):
    return {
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
        "language": "en",
    }


def test_add_purchase(test_db):
    test_db.add_purchase(create_purchase())

    records = test_db.get_all_purchases()

    assert any(row[0] == "OPS001" for row in records)


def test_search_purchase_by_supplier(test_db):
    test_db.add_purchase(create_purchase())

    records = test_db.get_purchases_by_supplier("Test Supplier")

    assert any(row[0] == "OPS001" for row in records)


def test_search_purchase_by_product(test_db):
    test_db.add_purchase(create_purchase())

    records = test_db.get_purchases_by_product("Rice")

    assert any(row[0] == "OPS001" for row in records)


def test_search_purchase_by_date(test_db):
    test_db.add_purchase(create_purchase())

    records = test_db.get_purchases_by_date(
        "2026-11-29", "2026-11-29"
    )

    assert any(row[0] == "OPS001" for row in records)


def test_update_purchase(test_db):
    test_db.add_purchase(create_purchase())

    updated = test_db.update_purchase(
        "OPS001",
        {"total_amount": 350, "unit_price": 70},
    )

    assert updated is True

    records = test_db.get_purchases_by_product("Rice")
    purchase = next(row for row in records if row[0] == "OPS001")

    assert purchase[5] == 350
    assert purchase[6] == 70


def test_update_purchase_supplier(test_db):
    test_db.add_purchase(create_purchase())

    updated = test_db.update_purchase(
        "OPS001",
        {"supplier_name": "Updated Supplier"},
    )

    assert updated is True

    records = test_db.get_purchases_by_supplier("Updated Supplier")

    assert any(row[0] == "OPS001" for row in records)