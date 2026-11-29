CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_name TEXT NOT NULL UNIQUE,
    contact_number TEXT,
    address TEXT
);


CREATE TABLE IF NOT EXISTS purchases (
    purchase_id TEXT PRIMARY KEY,
    item_name TEXT NOT NULL,
    canonical_item TEXT,
    supplier_id INTEGER,
    quantity REAL NOT NULL,
    unit TEXT NOT NULL,
    total_amount REAL NOT NULL,
    unit_price REAL NOT NULL,
    purchase_date DATE NOT NULL,
    source_type TEXT,
    language TEXT,

    FOREIGN KEY (supplier_id)
    REFERENCES suppliers(supplier_id)
);


CREATE TABLE IF NOT EXISTS price_assessments (
    assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    purchase_id TEXT NOT NULL,
    reference_price REAL,
    price_difference REAL,
    percentage_difference REAL,
    verdict TEXT,
    suggestion TEXT,

    FOREIGN KEY (purchase_id)
    REFERENCES purchases(purchase_id)
);