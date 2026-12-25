"""StockFlow - a simple inventory management application.

Run it with:

    streamlit run app.py
"""

import streamlit as st

import database
import inventory
import styles


def show_dashboard():
    """Dashboard page: the headline numbers for the whole inventory."""
    st.title("Dashboard")
    st.caption("A live overview of your inventory.")

    products = inventory.get_products()
    metrics = inventory.get_dashboard_metrics(products)

    card_1, card_2, card_3, card_4 = st.columns(4)
    with card_1:
        styles.kpi_card(
            label="Total Products",
            value=f"{metrics['total_products']:,}",
            note=f"Across {metrics['total_categories']} categories",
            icon="box",
            color=styles.PRIMARY_BLUE,
        )
    with card_2:
        styles.kpi_card(
            label="Total Stock Quantity",
            value=f"{metrics['total_quantity']:,}",
            note="Units on hand",
            icon="layers",
            color=styles.GREEN,
        )
    with card_3:
        styles.kpi_card(
            label="Total Inventory Value",
            value=f"${metrics['total_value']:,.2f}",
            note="At current unit prices",
            icon="dollar",
            color=styles.PRIMARY_BLUE,
        )
    with card_4:
        styles.kpi_card(
            label="Low Stock Products",
            value=f"{metrics['low_stock_count']:,}",
            note=f"Plus {metrics['out_of_stock_count']} out of stock",
            icon="alert",
            color=styles.ORANGE,
        )


def show_products():
    """Products page: every product with its value and stock status."""
    st.title("Products")

    products = inventory.get_products()
    st.caption(f"{len(products)} products in the catalog.")

    # Color the Status column so problems stand out at a glance.
    styled_products = products.style.map(styles.status_cell_style, subset=["status"])

    st.dataframe(
        styled_products,
        hide_index=True,
        width="stretch",
        height="content",
        column_config={
            "id": st.column_config.NumberColumn("ID"),
            "sku": st.column_config.TextColumn("SKU"),
            "name": st.column_config.TextColumn("Product Name"),
            "category": st.column_config.TextColumn("Category"),
            "unit_price": st.column_config.NumberColumn("Unit Price", format="dollar"),
            "quantity": st.column_config.NumberColumn("Stock Quantity"),
            "minimum_stock": st.column_config.NumberColumn("Min. Stock"),
            "inventory_value": st.column_config.NumberColumn(
                "Inventory Value", format="dollar"
            ),
            "status": st.column_config.TextColumn("Status"),
        },
    )


def show_sidebar(pages):
    """Sidebar: application name and the links to each page."""
    with st.sidebar:
        styles.sidebar_brand()
        for page in pages:
            st.page_link(page)
        styles.sidebar_footer("Local demo environment<br>Data stored in SQLite")


def main():
    st.set_page_config(
        page_title="StockFlow",
        page_icon=":material/inventory_2:",
        layout="wide",
    )
    styles.apply_styles()
    database.init_database()

    pages = [
        st.Page(show_dashboard, title="Dashboard", icon=":material/dashboard:", default=True),
        st.Page(show_products, title="Products", icon=":material/inventory_2:"),
    ]

    # The default menu is hidden so the sidebar can show our own branded one.
    current_page = st.navigation(pages, position="hidden")
    show_sidebar(pages)
    styles.highlight_active_page(current_page)
    current_page.run()


main()
