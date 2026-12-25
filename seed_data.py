"""Sample data for StockFlow demonstrations.

The products below cover five categories and include healthy,
low-stock and out-of-stock items so every part of the dashboard
has something to show.
"""

from datetime import datetime

# (sku, name, category, unit_price, quantity, minimum_stock)
SAMPLE_PRODUCTS = [
    # Electronics
    ("ELE-001", "Dell 27-inch Monitor", "Electronics", 289.99, 24, 8),
    ("ELE-002", "Mechanical Keyboard", "Electronics", 89.99, 35, 10),
    ("ELE-003", "External SSD 1TB", "Electronics", 119.99, 6, 10),
    ("ELE-004", "HD Webcam 1080p", "Electronics", 69.99, 0, 5),
    ("ELE-005", "Noise-Cancelling Headset", "Electronics", 149.00, 18, 6),
    # Office Supplies
    ("OFF-001", "Printer Paper A4 (500 Sheets)", "Office Supplies", 6.49, 220, 50),
    ("OFF-002", "Ballpoint Pens (Box of 12)", "Office Supplies", 4.99, 140, 40),
    ("OFF-003", "Sticky Notes (Pack of 6)", "Office Supplies", 5.49, 12, 30),
    ("OFF-004", "Desktop Stapler", "Office Supplies", 12.99, 45, 15),
    # Furniture
    ("FUR-001", "Ergonomic Office Chair", "Furniture", 249.00, 14, 5),
    ("FUR-002", "Standing Desk", "Furniture", 499.00, 3, 4),
    ("FUR-003", "Filing Cabinet", "Furniture", 179.00, 9, 3),
    # Accessories
    ("ACC-001", "Logitech Wireless Mouse", "Accessories", 29.99, 60, 20),
    ("ACC-002", "USB-C Hub 7-in-1", "Accessories", 45.99, 8, 12),
    ("ACC-003", "Laptop Stand", "Accessories", 39.99, 27, 10),
    ("ACC-004", "HDMI Cable 2m", "Accessories", 9.99, 0, 25),
    # Networking
    ("NET-001", "Wireless Router AX3000", "Networking", 129.99, 11, 5),
    ("NET-002", "Ethernet Cable Cat6 5m", "Networking", 7.99, 95, 30),
    ("NET-003", "8-Port Network Switch", "Networking", 34.99, 4, 6),
    ("NET-004", "Wi-Fi Range Extender", "Networking", 49.99, 0, 5),
]


def seed_products(connection):
    """Insert the sample products using an open database connection."""
    now = datetime.now().isoformat(timespec="seconds")
    rows = [product + (now, now) for product in SAMPLE_PRODUCTS]

    connection.executemany(
        """
        INSERT INTO products
            (sku, name, category, unit_price, quantity, minimum_stock,
             created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
