
import sqlite3
from uuid import uuid4

from utils.validators import PurchaseRecord
from database.db import add_purchase


def create_purchase(purchase_data: dict) -> dict:
    """
    Validate a purchase, generate a unique ID,
    and permanently save it to the database.
    """

    purchase = PurchaseRecord(**purchase_data)

    record = purchase.model_dump()

    record["purchase_id"] = f"P_{uuid4().hex}"
    record["unit_price"] = purchase.unit_price
    record["purchase_date"] = purchase.purchase_date.isoformat()

    try:
        add_purchase(record)
    except sqlite3.Error as error:
        raise ValueError(
            f"Purchase could not be saved to the database: {error}"
        ) from error

    return record

import sqlite3
from uuid import uuid4

from utils.validators import PurchaseRecord
from database.db import add_purchase


def create_purchase(purchase_data: dict) -> dict:
    """
    Validate a purchase, generate a unique ID,
    and permanently save it to the database.
    """

    purchase = PurchaseRecord(**purchase_data)

    record = purchase.model_dump()

    record["purchase_id"] = f"P_{uuid4().hex}"
    record["unit_price"] = purchase.unit_price
    record["purchase_date"] = purchase.purchase_date.isoformat()

    try:
        add_purchase(record)
    except sqlite3.Error as error:
        raise ValueError(
            f"Purchase could not be saved to the database: {error}"
        ) from error

    return record
