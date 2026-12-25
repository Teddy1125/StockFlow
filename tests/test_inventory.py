"""Automated tests for StockFlow.

Every test that touches the database uses a temporary file, so the
demonstration database in data/ is never modified.
"""

import pytest

import database
import inventory
import seed_data


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    """Point the application at a fresh temporary database."""
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test_stockflow.db")
    database.init_database()


# --- Inventory value ---------------------------------------------------------

def test_inventory_value_is_price_times_quantity():
    assert inventory.calculate_inventory_value(29.99, 10) == 299.90


def test_inventory_value_is_zero_when_out_of_stock():
    assert inventory.calculate_inventory_value(149.00, 0) == 0


# --- Inventory status --------------------------------------------------------

def test_status_is_out_of_stock_when_quantity_is_zero():
    assert inventory.calculate_inventory_status(0, 5) == inventory.STATUS_OUT_OF_STOCK


def test_status_is_low_stock_when_quantity_is_below_minimum():
    assert inventory.calculate_inventory_status(3, 5) == inventory.STATUS_LOW_STOCK


def test_status_is_low_stock_when_quantity_equals_minimum():
    assert inventory.calculate_inventory_status(5, 5) == inventory.STATUS_LOW_STOCK


def test_status_is_in_stock_when_quantity_is_above_minimum():
    assert inventory.calculate_inventory_status(6, 5) == inventory.STATUS_IN_STOCK


# --- Database setup and sample data ------------------------------------------

def test_first_run_loads_sample_products(test_database):
    products = inventory.get_products()

    assert len(products) == len(seed_data.SAMPLE_PRODUCTS)


def test_restarting_does_not_load_sample_products_twice(test_database):
    database.init_database()

    products = inventory.get_products()
    assert len(products) == len(seed_data.SAMPLE_PRODUCTS)


def test_sample_data_covers_every_inventory_status(test_database):
    statuses = set(inventory.get_products()["status"])

    assert statuses == {
        inventory.STATUS_IN_STOCK,
        inventory.STATUS_LOW_STOCK,
        inventory.STATUS_OUT_OF_STOCK,
    }


def test_dashboard_metrics_match_the_product_table(test_database):
    products = inventory.get_products()
    metrics = inventory.get_dashboard_metrics(products)

    assert metrics["total_products"] == len(products)
    assert metrics["total_quantity"] == products["quantity"].sum()
    assert metrics["total_value"] == pytest.approx(products["inventory_value"].sum())
