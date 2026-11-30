import pandas as pd
import backend.report_engine as reports


def sample_dataframe():
    return pd.DataFrame([
        {
            "item_name": "Rice",
            "supplier_name": "Supplier A",
            "total_amount": 300,
            "purchase_date": "2026-11-01",
        },
        {
            "item_name": "Sugar",
            "supplier_name": "Supplier A",
            "total_amount": 200,
            "purchase_date": "2026-11-15",
        },
        {
            "item_name": "Rice",
            "supplier_name": "Supplier B",
            "total_amount": 400,
            "purchase_date": "2026-12-01",
        },
    ])


def test_total_expenditure(monkeypatch):
    monkeypatch.setattr(
        reports, "get_purchase_data", sample_dataframe
    )

    assert reports.calculate_total_expenditure() == 900


def test_monthly_expenditure(monkeypatch):
    monkeypatch.setattr(
        reports, "get_purchase_data", sample_dataframe
    )

    result = reports.calculate_monthly_expenditure()

    assert list(result.columns) == ["month", "total_amount"]

    november = result[result["month"] == "2026-11"]
    december = result[result["month"] == "2026-12"]

    assert november.iloc[0]["total_amount"] == 500
    assert december.iloc[0]["total_amount"] == 400


def test_supplier_expenditure(monkeypatch):
    monkeypatch.setattr(
        reports, "get_purchase_data", sample_dataframe
    )

    result = reports.calculate_supplier_expenditure()

    supplier_a = result[
        result["supplier_name"] == "Supplier A"
    ]

    assert supplier_a.iloc[0]["total_amount"] == 500


def test_product_expenditure(monkeypatch):
    monkeypatch.setattr(
        reports, "get_purchase_data", sample_dataframe
    )

    result = reports.calculate_product_expenditure()

    rice = result[result["item_name"] == "Rice"]

    assert rice.iloc[0]["total_amount"] == 700


def test_reports_with_empty_database(monkeypatch):
    empty_data = lambda: pd.DataFrame(
        columns=[
            "item_name",
            "supplier_name",
            "total_amount",
            "purchase_date",
        ]
    )

    monkeypatch.setattr(
        reports, "get_purchase_data", empty_data
    )

    assert reports.calculate_total_expenditure() == 0
    assert reports.calculate_monthly_expenditure().empty
    assert reports.calculate_supplier_expenditure().empty
    assert reports.calculate_product_expenditure().empty