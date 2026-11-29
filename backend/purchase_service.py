
from utils.validators import PurchaseRecord


def create_purchase(purchase_data: dict) -> dict:
    """
    Validate purchase details and prepare
    a record for the rest of the application.
    """
    purchase = PurchaseRecord(**purchase_data)

    record = purchase.model_dump()

    record["unit_price"] = purchase.unit_price
    record["purchase_date"] = purchase.purchase_date.isoformat()

    return record
