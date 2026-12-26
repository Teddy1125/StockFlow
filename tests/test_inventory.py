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


# --- Adding products ---------------------------------------------------------

def add_test_product(sku="TST-001", name="Test Product", category="Electronics",
                     unit_price=10.00, quantity=5, minimum_stock=2):
    """Add a product, letting each test override only the detail it cares about."""
    return inventory.add_product(sku, name, category, unit_price, quantity, minimum_stock)


def find_product(product_id):
    """Return one product row from the product table, or None if it is not listed."""
    products = inventory.get_products()
    matches = products[products["id"] == product_id]
    return None if matches.empty else matches.iloc[0]


def test_added_product_appears_in_the_product_list(test_database):
    product_id = add_test_product(sku="TST-001", name="Test Product",
                                  unit_price=10.00, quantity=5)

    product = find_product(product_id)
    assert product["sku"] == "TST-001"
    assert product["name"] == "Test Product"
    assert product["inventory_value"] == 50.00


def test_sku_is_saved_in_uppercase_without_extra_spaces(test_database):
    product_id = add_test_product(sku="  tst-002 ")

    assert find_product(product_id)["sku"] == "TST-002"


def test_duplicate_sku_is_rejected(test_database):
    add_test_product(sku="TST-001")

    with pytest.raises(inventory.ValidationError, match="already used"):
        add_test_product(sku="TST-001", name="Another Product")


def test_duplicate_sku_is_rejected_regardless_of_letter_case(test_database):
    add_test_product(sku="TST-001")

    with pytest.raises(inventory.ValidationError, match="already used"):
        add_test_product(sku="tst-001")


def test_rejected_product_is_not_saved(test_database):
    count_before = len(inventory.get_products())

    with pytest.raises(inventory.ValidationError):
        add_test_product(unit_price=-1)

    assert len(inventory.get_products()) == count_before


# --- Input validation --------------------------------------------------------

def test_negative_price_is_rejected(test_database):
    with pytest.raises(inventory.ValidationError, match="price"):
        add_test_product(unit_price=-0.01)


def test_negative_quantity_is_rejected(test_database):
    with pytest.raises(inventory.ValidationError, match="quantity"):
        add_test_product(quantity=-1)


def test_negative_minimum_stock_is_rejected(test_database):
    with pytest.raises(inventory.ValidationError, match="Minimum stock"):
        add_test_product(minimum_stock=-1)


def test_blank_sku_is_rejected(test_database):
    with pytest.raises(inventory.ValidationError, match="SKU is required"):
        add_test_product(sku="   ")


def test_blank_name_is_rejected(test_database):
    with pytest.raises(inventory.ValidationError, match="name is required"):
        add_test_product(name="")


def test_unknown_category_is_rejected(test_database):
    with pytest.raises(inventory.ValidationError, match="category"):
        add_test_product(category="Groceries")


# --- Editing products --------------------------------------------------------

def test_updated_product_shows_new_details(test_database):
    product_id = add_test_product(quantity=5, minimum_stock=2)

    inventory.update_product(product_id, "TST-001", "Renamed Product", "Furniture",
                             25.00, 5, 10)

    product = find_product(product_id)
    assert product["name"] == "Renamed Product"
    assert product["category"] == "Furniture"
    assert product["inventory_value"] == 125.00
    # Raising the minimum above the quantity turns the product into Low Stock.
    assert product["status"] == inventory.STATUS_LOW_STOCK


def test_product_can_be_saved_without_changing_its_sku(test_database):
    product_id = add_test_product(sku="TST-001")

    inventory.update_product(product_id, "TST-001", "Test Product", "Electronics",
                             12.50, 5, 2)

    assert find_product(product_id)["unit_price"] == 12.50


def test_update_cannot_take_another_products_sku(test_database):
    add_test_product(sku="TST-001")
    second_id = add_test_product(sku="TST-002")

    with pytest.raises(inventory.ValidationError, match="already used"):
        inventory.update_product(second_id, "TST-001", "Test Product", "Electronics",
                                 10.00, 5, 2)


# --- Deleting products -------------------------------------------------------

def test_deleted_product_disappears_from_the_product_list(test_database):
    product_id = add_test_product()

    inventory.delete_product(product_id)

    assert find_product(product_id) is None


def test_deleted_product_is_kept_in_the_database(test_database):
    product_id = add_test_product()

    inventory.delete_product(product_id)

    with database.get_connection() as connection:
        row = connection.execute(
            "SELECT is_active FROM products WHERE id = ?", (product_id,)
        ).fetchone()
    assert row is not None
    assert row["is_active"] == 0


def test_deleted_products_are_left_out_of_dashboard_metrics(test_database):
    product_id = add_test_product(quantity=5)
    quantity_before = inventory.get_dashboard_metrics(inventory.get_products())["total_quantity"]

    inventory.delete_product(product_id)

    quantity_after = inventory.get_dashboard_metrics(inventory.get_products())["total_quantity"]
    assert quantity_after == quantity_before - 5


def test_sku_of_a_deleted_product_cannot_be_reused(test_database):
    product_id = add_test_product(sku="TST-001")
    inventory.delete_product(product_id)

    with pytest.raises(inventory.ValidationError, match="deleted product"):
        add_test_product(sku="TST-001")

