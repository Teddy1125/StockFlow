# StockFlow

StockFlow is a small inventory management application built with Python and
Streamlit. It tracks products, stock levels and inventory value, and stores
everything in a local SQLite database, so it runs on any computer without
accounts, servers or internet access.

The project is developed in small milestones to demonstrate a realistic
Git and GitHub workflow: feature branches, pull requests, bug fixes and
merge conflicts.

## Features

Available now:

- Dashboard with four key metrics: total products, total stock quantity,
  total inventory value and low-stock products
- Product list showing price, stock, inventory value and status
- Add, edit and delete products, with a confirmation before deleting
- Input validation: required fields, unique SKUs, no negative prices or
  quantities
- Automatic inventory status: In Stock, Low Stock or Out of Stock
- Local SQLite database created automatically on first run
- 20 sample products across five categories

Planned:

| Milestone | Feature |
|-----------|---------|
| 3 | Stock In / Stock Out transactions with history |
| 4 | Dashboard charts, low-stock alerts and recent transactions |
| 5 | Product search and filters |
| 6 | Reports and CSV export |

### How inventory is calculated

| Value | Rule |
|-------|------|
| Inventory Value | Unit Price x Stock Quantity |
| Out of Stock | Quantity is zero |
| Low Stock | Quantity is above zero and at or below the minimum stock level |
| In Stock | Quantity is above the minimum stock level |

### How deleting works

Deleting a product hides it rather than erasing it. The row stays in the
database marked as inactive, so it no longer appears in lists or totals, but
its record and history are preserved. Because of this, the SKU of a deleted
product cannot be reused.

## Technology stack

| Tool | Purpose |
|------|---------|
| Python 3.11+ | Programming language |
| Streamlit | User interface |
| SQLite | Local database (built into Python) |
| Pandas | Working with tables of data |
| Plotly | Interactive charts |
| Pytest | Automated tests |

## Project structure

```
stockflow/
    app.py              Pages and navigation (start here)
    database.py         Database connection and table setup
    inventory.py        Business rules: inventory value, status, metrics
    styles.py           Colors, CSS and reusable visual components
    seed_data.py        Sample products
    reset_demo.py       Restores the sample data
    requirements.txt    Python packages the project needs
    pytest.ini          Test settings
    .streamlit/
        config.toml     Application theme
    tests/
        test_inventory.py
    data/
        stockflow.db    Created automatically, not stored in Git
```

## Installation

You need [Python 3.11 or newer](https://www.python.org/downloads/) and
[Git](https://git-scm.com/downloads).

### 1. Get the code

```
git clone https://github.com/<your-username>/stockflow.git
cd stockflow
```

### 2. Create a virtual environment (Windows)

A virtual environment keeps this project's packages separate from the rest
of your computer.

PowerShell:

```
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Command Prompt:

```
python -m venv .venv
.venv\Scripts\activate.bat
```

If PowerShell refuses to run the activation script, allow scripts for the
current window only and try again:

```
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

On macOS or Linux, activate with `source .venv/bin/activate`.

### 3. Install the packages

```
pip install -r requirements.txt
```

## Run the application

```
streamlit run app.py
```

The application opens in your browser at http://localhost:8501.
Press `Ctrl+C` in the terminal to stop it.

## Run the tests

```
pytest
```

The tests use a temporary database, so they never change your real data.

## Reset the sample data

To return the database to its original 20 sample products:

```
python reset_demo.py
```

Then refresh the browser page.

## Git workflow

Every change follows the same path:

1. Start from an up-to-date `main` branch.
2. Create a branch for one feature or one fix.
3. Make the change and commit it with a clear message.
4. Push the branch to GitHub and open a pull request.
5. Review, merge, then update your local `main`.

| Branch | Purpose |
|--------|---------|
| `main` | Stable, working application |
| `feature/product-management` | Add, edit and delete products |
| `feature/stock-transactions` | Stock In / Stock Out and history |
| `feature/dashboard-charts` | Dashboard charts and alerts |
| `feature/product-search` | Search and filters |
| `feature/inventory-reports` | Reports and CSV export |
| `bugfix/stock-validation` | Fix for a stock validation bug |

Commit messages follow the pattern `type: short description`, for example
`feat: add product search and filtering` or
`fix: prevent stock withdrawals exceeding available inventory`.

### Example Git commands

```
git status                               # What has changed?
git switch -c feature/product-search     # Create a branch and move to it
git add .                                # Choose the changes to save
git commit -m "feat: add product search and filtering"
git push -u origin feature/product-search   # Upload the branch to GitHub

git switch main                          # Go back to main
git pull                                 # Download the merged changes
git log --oneline --graph                # View the project history
```

A full walkthrough is in [PRESENTATION_GUIDE.md](PRESENTATION_GUIDE.md).
