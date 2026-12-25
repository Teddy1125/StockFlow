"""Inventory business logic for StockFlow.

The rules that decide what a product is worth and whether it is
running low live here, separate from the user interface.
"""

from datetime import datetime

import pandas as pd

import database

STATUS_IN_STOCK = "In Stock"
STATUS_LOW_STOCK = "Low Stock"
STATUS_OUT_OF_STOCK = "Out of Stock"

CATEGORIES = [
    "Electronics",
    "Office Supplies",
    "Furniture",
    "Accessories",
    "Networking",
]

MAX_SKU_LENGTH = 20
MAX_NAME_LENGTH = 100


class ValidationError(ValueError):
    """Raised when product details break a business rule.

    The message is written for the user and is shown in the interface.
    """


def calculate_inventory_value(unit_price, quantity):
    """Inventory Value = Unit Price x Stock Quantity."""
    return round(unit_price * quantity, 2)


def calculate_inventory_status(quantity, minimum_stock):
    """Classify a product by comparing its stock with its minimum level."""
    if quantity == 0:
        return STATUS_OUT_OF_STOCK
    if quantity <= minimum_stock:
        return STATUS_LOW_STOCK
    return STATUS_IN_STOCK


def get_products():
    """Return all active products with their calculated value and status."""
    with database.get_connection() as connection:
        products = pd.read_sql_query(
            """
            SELECT id, sku, name, category, unit_price, quantity, minimum_stock
            FROM products
            WHERE is_active = 1
            ORDER BY id
            """,
            connection,
        )

    # Value and status are calculated, never stored, so they cannot go stale.
    products["inventory_value"] = [
        calculate_inventory_value(price, quantity)
        for price, quantity in zip(products["unit_price"], products["quantity"])
    ]
    products["status"] = [
        calculate_inventory_status(quantity, minimum)
        for quantity, minimum in zip(products["quantity"], products["minimum_stock"])
    ]
    return products


def get_dashboard_metrics(products):
    """Summarize the product table into the headline dashboard numbers."""
    return {
        "total_products": len(products),
        "total_categories": products["category"].nunique(),
        "total_quantity": int(products["quantity"].sum()),
        "total_value": float(products["inventory_value"].sum()),
        "low_stock_count": int((products["status"] == STATUS_LOW_STOCK).sum()),
        "out_of_stock_count": int((products["status"] == STATUS_OUT_OF_STOCK).sum()),
    }


# --- Product management -------------------------------------------------------

def validate_product(sku, name, category, unit_price, quantity, minimum_stock):
    """Check product details and return them cleaned up.

    Raises ValidationError describing the first problem found.
    """
    sku = (sku or "").strip().upper()
    name = (name or "").strip()

    if not sku:
        raise ValidationError("SKU is required.")
    if len(sku) > MAX_SKU_LENGTH:
        raise ValidationError(f"SKU cannot be longer than {MAX_SKU_LENGTH} characters.")
    if " " in sku:
        raise ValidationError("SKU cannot contain spaces.")
    if not name:
        raise ValidationError("Product name is required.")
    if len(name) > MAX_NAME_LENGTH:
        raise ValidationError(
            f"Product name cannot be longer than {MAX_NAME_LENGTH} characters."
        )
    if category not in CATEGORIES:
        raise ValidationError("Please choose a valid category.")
    if unit_price is None or unit_price < 0:
        raise ValidationError("Unit price cannot be negative.")
    if quantity is None or quantity < 0:
        raise ValidationError("Stock quantity cannot be negative.")
    if minimum_stock is None or minimum_stock < 0:
        raise ValidationError("Minimum stock level cannot be negative.")

    return {
        "sku": sku,
        "name": name,
        "category": category,
        "unit_price": round(float(unit_price), 2),
        "quantity": int(quantity),
        "minimum_stock": int(minimum_stock),
    }


def check_sku_is_available(connection, sku, ignore_product_id=None):
    """Make sure no other product, active or deleted, already uses this SKU."""
    existing = connection.execute(
        "SELECT id, name, is_active FROM products WHERE sku = ?", (sku,)
    ).fetchone()

    if existing is None or existing["id"] == ignore_product_id:
        return
    if existing["is_active"]:
        raise ValidationError(f"SKU {sku} is already used by {existing['name']}.")
    # SKUs of deleted products stay reserved so old records never become ambiguous.
    raise ValidationError(f"SKU {sku} belonged to a deleted product and cannot be reused.")


def add_product(sku, name, category, unit_price, quantity, minimum_stock):
    """Create a new product and return its ID."""
    product = validate_product(sku, name, category, unit_price, quantity, minimum_stock)
    now = datetime.now().isoformat(timespec="seconds")

    with database.get_connection() as connection:
        check_sku_is_available(connection, product["sku"])
        cursor = connection.execute(
            """
            INSERT INTO products
                (sku, name, category, unit_price, quantity, minimum_stock,
                 created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                product["sku"],
                product["name"],
                product["category"],
                product["unit_price"],
                product["quantity"],
                product["minimum_stock"],
                now,
                now,
            ),
        )
        return cursor.lastrowid


def update_product(product_id, sku, name, category, unit_price, quantity, minimum_stock):
    """Save new details for an existing product."""
    product = validate_product(sku, name, category, unit_price, quantity, minimum_stock)
    now = datetime.now().isoformat(timespec="seconds")

    with database.get_connection() as connection:
        check_sku_is_available(connection, product["sku"], ignore_product_id=product_id)
        cursor = connection.execute(
            """
            UPDATE products
            SET sku = ?, name = ?, category = ?, unit_price = ?,
                quantity = ?, minimum_stock = ?, updated_at = ?
            WHERE id = ? AND is_active = 1
            """,
            (
                product["sku"],
                product["name"],
                product["category"],
                product["unit_price"],
                product["quantity"],
                product["minimum_stock"],
                now,
                product_id,
            ),
        )
        if cursor.rowcount == 0:
            raise ValidationError("This product no longer exists.")


def delete_product(product_id):
    """Remove a product from the catalog without erasing its record.

    The row is only marked as inactive (a "soft delete"). It disappears
    from every list and total, but its ID and history stay in the database.
    """
    now = datetime.now().isoformat(timespec="seconds")

    with database.get_connection() as connection:
        cursor = connection.execute(
            "UPDATE products SET is_active = 0, updated_at = ? WHERE id = ? AND is_active = 1",
            (now, product_id),
        )
        if cursor.rowcount == 0:
            raise ValidationError("This product no longer exists.")
