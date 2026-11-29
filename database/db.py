import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "bhaavwatch.db")


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# 1. Initialize database
def initialize_database():
    connection = get_connection()

    schema_path = os.path.join(BASE_DIR, "schema.sql")

    with open(schema_path, "r") as file:
        schema = file.read()

    connection.executescript(schema)

    connection.commit()
    connection.close()


# 2. Add a new purchase
def add_purchase(purchase):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO suppliers (supplier_name)
            VALUES (?)
            ON CONFLICT(supplier_name) DO NOTHING
        """, (purchase["supplier_name"],))

        cursor.execute("""
            SELECT supplier_id FROM suppliers
            WHERE supplier_name = ?
        """, (purchase["supplier_name"],))

        supplier_id = cursor.fetchone()[0]

        cursor.execute("""
            INSERT INTO purchases (
                purchase_id, item_name, canonical_item,
                supplier_id, quantity, unit, total_amount,
                unit_price, purchase_date, source_type, language
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            purchase["purchase_id"],
            purchase["item_name"],
            purchase.get("canonical_item"),
            supplier_id,
            purchase["quantity"],
            purchase["unit"],
            purchase["total_amount"],
            purchase["unit_price"],
            purchase["purchase_date"],
            purchase.get("source_type"),
            purchase.get("language")
        ))

        connection.commit()

    finally:
        connection.close()


# 3. Retrieve all purchases
def get_all_purchases():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            purchases.purchase_id,
            purchases.item_name,
            suppliers.supplier_name,
            purchases.quantity,
            purchases.unit,
            purchases.total_amount,
            purchases.unit_price,
            purchases.purchase_date
        FROM purchases
        LEFT JOIN suppliers
        ON purchases.supplier_id = suppliers.supplier_id
        ORDER BY purchases.purchase_date DESC
    """)

    records = cursor.fetchall()
    connection.close()

    return records


# 4. Retrieve purchases by supplier
def get_purchases_by_supplier(supplier_name):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            purchases.purchase_id,
            purchases.item_name,
            suppliers.supplier_name,
            purchases.quantity,
            purchases.unit,
            purchases.total_amount,
            purchases.unit_price,
            purchases.purchase_date
        FROM purchases
        LEFT JOIN suppliers
        ON purchases.supplier_id = suppliers.supplier_id
        WHERE suppliers.supplier_name = ?
        ORDER BY purchases.purchase_date DESC
    """, (supplier_name,))

    records = cursor.fetchall()
    connection.close()

    return records


# 5. Retrieve purchases by product
def get_purchases_by_product(item_name):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            purchases.purchase_id,
            purchases.item_name,
            suppliers.supplier_name,
            purchases.quantity,
            purchases.unit,
            purchases.total_amount,
            purchases.unit_price,
            purchases.purchase_date
        FROM purchases
        LEFT JOIN suppliers
        ON purchases.supplier_id = suppliers.supplier_id
        WHERE purchases.item_name = ?
        ORDER BY purchases.purchase_date DESC
    """, (item_name,))

    records = cursor.fetchall()
    connection.close()

    return records


# 6. Retrieve purchases within a date range
def get_purchases_by_date(start_date, end_date):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            purchases.purchase_id,
            purchases.item_name,
            suppliers.supplier_name,
            purchases.quantity,
            purchases.unit,
            purchases.total_amount,
            purchases.unit_price,
            purchases.purchase_date
        FROM purchases
        LEFT JOIN suppliers
        ON purchases.supplier_id = suppliers.supplier_id
        WHERE purchases.purchase_date BETWEEN ? AND ?
        ORDER BY purchases.purchase_date DESC
    """, (start_date, end_date))

    records = cursor.fetchall()
    connection.close()

    return records


# 7. Update an existing purchase
def update_purchase(purchase_id, updates):

    allowed_fields = [
        "item_name",
        "canonical_item",
        "quantity",
        "unit",
        "total_amount",
        "unit_price",
        "purchase_date",
        "source_type",
        "language"
    ]

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Update supplier separately if required
        if "supplier_name" in updates:

            supplier_name = updates.pop("supplier_name")

            cursor.execute("""
                INSERT INTO suppliers (supplier_name)
                VALUES (?)
                ON CONFLICT(supplier_name) DO NOTHING
            """, (supplier_name,))

            cursor.execute("""
                SELECT supplier_id FROM suppliers
                WHERE supplier_name = ?
            """, (supplier_name,))

            supplier_id = cursor.fetchone()[0]

            cursor.execute("""
                UPDATE purchases
                SET supplier_id = ?
                WHERE purchase_id = ?
            """, (supplier_id, purchase_id))

        # Update other purchase details
        fields = {
            key: value
            for key, value in updates.items()
            if key in allowed_fields
        }

        if fields:
            set_clause = ", ".join(
                [f"{key} = ?" for key in fields]
            )

            values = list(fields.values())
            values.append(purchase_id)

            cursor.execute(
                f"""
                UPDATE purchases
                SET {set_clause}
                WHERE purchase_id = ?
                """,
                values
            )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


# 8. Save price assessment results
def add_price_assessment(assessment):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO price_assessments (
                purchase_id,
                reference_price,
                price_difference,
                percentage_difference,
                verdict,
                suggestion
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            assessment["purchase_id"],
            assessment["reference_price"],
            assessment["price_difference"],
            assessment["percentage_difference"],
            assessment["verdict"],
            assessment["suggestion"]
        ))

        connection.commit()

    finally:
        connection.close()


# 9. Retrieve all price assessment results
def get_all_price_assessments():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM price_assessments
        ORDER BY assessment_id
    """)

    records = cursor.fetchall()
    connection.close()

    return records


# 10. Retrieve assessment by purchase ID
def get_assessment_by_purchase(purchase_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM price_assessments
        WHERE purchase_id = ?
    """, (purchase_id,))

    records = cursor.fetchall()
    connection.close()

    return records
# 11. Get total number of suppliers
def get_total_suppliers():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM suppliers
    """)

    total = cursor.fetchone()[0]
    connection.close()

    return total


# 12. Get total number of products
def get_total_products():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(DISTINCT item_name)
        FROM purchases
    """)

    total = cursor.fetchone()[0]
    connection.close()

    return total