"""SQLite database setup for StockFlow.

This module knows how to open the database, create the tables,
and load the sample data the first time the application runs.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

import seed_data

# The database is a single local file. Tests point this at a temporary file.
DB_PATH = Path(__file__).parent / "data" / "stockflow.db"

CREATE_PRODUCTS_TABLE = """
CREATE TABLE IF NOT EXISTS products (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    sku           TEXT    NOT NULL UNIQUE,
    name          TEXT    NOT NULL,
    category      TEXT    NOT NULL,
    unit_price    REAL    NOT NULL CHECK (unit_price >= 0),
    quantity      INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    minimum_stock INTEGER NOT NULL DEFAULT 0 CHECK (minimum_stock >= 0),
    is_active     INTEGER NOT NULL DEFAULT 1,
    created_at    TEXT    NOT NULL,
    updated_at    TEXT    NOT NULL
)
"""


@contextmanager
def get_connection():
    """Open a database connection that always cleans up after itself.

    Everything inside one `with get_connection()` block is a single
    database transaction: it is saved if the block succeeds and
    rolled back if an error happens.
    """
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def create_tables(connection):
    """Create the tables if they do not exist yet."""
    connection.execute(CREATE_PRODUCTS_TABLE)


def init_database():
    """Prepare the database when the application starts.

    Sample data is only loaded when the database file is created for
    the first time, so restarting the app never overwrites real changes.
    """
    is_first_run = not DB_PATH.exists()

    with get_connection() as connection:
        create_tables(connection)
        if is_first_run:
            seed_data.seed_products(connection)


def reset_database():
    """Delete all data and load the sample data again (used before a demo)."""
    with get_connection() as connection:
        connection.execute("DROP TABLE IF EXISTS products")
        create_tables(connection)
        seed_data.seed_products(connection)
