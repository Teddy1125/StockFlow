"""Inventory business logic for StockFlow.

The rules that decide what a product is worth and whether it is
running low live here, separate from the user interface.
"""

import pandas as pd

import database

STATUS_IN_STOCK = "In Stock"
STATUS_LOW_STOCK = "Low Stock"
STATUS_OUT_OF_STOCK = "Out of Stock"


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
