"""Reset StockFlow to its original sample data.

Run this before a presentation:

    python reset_demo.py
"""

import database

if __name__ == "__main__":
    database.reset_database()
    print(f"Demo data restored in {database.DB_PATH}")
