import pytest
import database.db as db


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_bhaavwatch.db"
    monkeypatch.setattr(db, "DB_PATH", str(db_path))
    db.initialize_database()
    return db


def sample_purchase(purchase_id="TEST001"):
    return {
        "purchase_id": purchase_id,
        "item_name": "Cooking Oil",
        "canonical_item": "cooking_oil",
        "supplier_name": "Ramesh Traders",
        "quantity": 10,
        "unit": "litre",
        "total_amount": 1500,
        "unit_price": 150,
        "purchase_date": "2026-11-29",
        "source_type": "manual",
        "language": "en",
    }


def test_database_initialization(test_db):
    connection = test_db.get_connection()

    try:
        tables = connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    finally:
        connection.close()

    table_names = {row[0] for row in tables}

    assert "suppliers" in table_names
    assert "purchases" in table_names
    assert "price_assessments" in table_names


def test_add_and_retrieve_purchase(test_db):
    purchase = sample_purchase()

    test_db.add_purchase(purchase)

    records = test_db.get_all_purchases()

    matching = [
        record for record in records
        if record[0] == purchase["purchase_id"]
    ]

    assert len(matching) == 1
    assert matching[0][1] == "Cooking Oil"
    assert matching[0][2] == "Ramesh Traders"
    assert matching[0][5] == 1500


def test_purchase_search_filters(test_db):
    purchase = sample_purchase("TEST002")
    test_db.add_purchase(purchase)

    assert any(
        row[0] == "TEST002"
        for row in test_db.get_purchases_by_supplier("Ramesh Traders")
    )

    assert any(
        row[0] == "TEST002"
        for row in test_db.get_purchases_by_product("Cooking Oil")
    )

    assert any(
        row[0] == "TEST002"
        for row in test_db.get_purchases_by_date(
            "2026-11-29", "2026-11-29"
        )
    )


def test_purchase_date_filter_excludes_other_dates(test_db):
    test_db.add_purchase(sample_purchase("TEST003"))

    records = test_db.get_purchases_by_date(
        "2026-12-01", "2026-12-31"
    )

    assert not any(row[0] == "TEST003" for row in records)