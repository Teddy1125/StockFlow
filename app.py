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


def show_flash_message():
    """Show the confirmation left behind by the last add, edit or delete."""
    message = st.session_state.pop("flash_message", None)
    if message:
        st.toast(message, icon=":material/check_circle:")


def finish_product_action(message):
    """Close the open dialog and confirm the change on the refreshed page."""
    st.session_state["flash_message"] = message
    # Giving the table a new key makes it forget which row was selected.
    st.session_state["products_table_version"] = (
        st.session_state.get("products_table_version", 0) + 1
    )
    st.rerun()


def product_form(product=None):
    """The form shared by the Add and Edit dialogs.

    `product` is None when adding, or the selected table row when editing.
    """
    is_new = product is None

    with st.form("product_form", border=False):
        sku = st.text_input(
            "SKU",
            value="" if is_new else product["sku"],
            max_chars=inventory.MAX_SKU_LENGTH,
            placeholder="For example ELE-006",
        )
        name = st.text_input(
            "Product name",
            value="" if is_new else product["name"],
            max_chars=inventory.MAX_NAME_LENGTH,
        )
        category = st.selectbox(
            "Category",
            inventory.CATEGORIES,
            index=0 if is_new else inventory.CATEGORIES.index(product["category"]),
        )

        price_column, quantity_column, minimum_column = st.columns(3)
        unit_price = price_column.number_input(
            "Unit price ($)",
            min_value=0.0,
            value=0.0 if is_new else float(product["unit_price"]),
            step=0.01,
            format="%.2f",
        )
        quantity = quantity_column.number_input(
            "Stock quantity",
            min_value=0,
            value=0 if is_new else int(product["quantity"]),
            step=1,
        )
        minimum_stock = minimum_column.number_input(
            "Minimum stock level",
            min_value=0,
            value=0 if is_new else int(product["minimum_stock"]),
            step=1,
        )

        submitted = st.form_submit_button(
            "Add product" if is_new else "Save changes", type="primary"
        )

    if not submitted:
        return

    # The business rules live in inventory.py. A broken rule comes back as a
    # ValidationError whose message is shown to the user.
    try:
        if is_new:
            inventory.add_product(sku, name, category, unit_price, quantity, minimum_stock)
        else:
            inventory.update_product(
                int(product["id"]), sku, name, category, unit_price, quantity, minimum_stock
            )
    except inventory.ValidationError as error:
        st.error(str(error))
        return

    finish_product_action(f"{name.strip()} was {'added' if is_new else 'updated'}.")


@st.dialog("Add product")
def add_product_dialog():
    product_form()


@st.dialog("Edit product")
def edit_product_dialog(product):
    product_form(product)


@st.dialog("Delete product")
def delete_product_dialog(product):
    """Ask for confirmation before removing a product from the catalog."""
    st.write(f"Are you sure you want to delete **{product['name']}** ({product['sku']})?")
    st.caption(
        "The product is removed from the catalog and from all totals. "
        "Its record is kept in the database, so this SKU cannot be used again."
    )

    cancel_column, delete_column = st.columns(2)
    if cancel_column.button("Cancel", width="stretch"):
        st.rerun()
    if delete_column.button("Delete product", type="primary", width="stretch"):
        try:
            inventory.delete_product(int(product["id"]))
        except inventory.ValidationError as error:
            st.error(str(error))
            return
        finish_product_action(f"{product['name']} was deleted.")


def show_products_table(products):
    """Show the product table and return the row the user selected, if any."""
    # Color the Status column so problems stand out at a glance.
    styled_products = products.style.map(styles.status_cell_style, subset=["status"])
    table_version = st.session_state.get("products_table_version", 0)

    table = st.dataframe(
        styled_products,
        key=f"products_table_{table_version}",
        on_select="rerun",
        selection_mode="single-row",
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

    selected_rows = table.selection.rows
    if not selected_rows:
        return None
    return products.iloc[selected_rows[0]]


def show_product_actions(selected_product):
    """Show the Add, Edit and Delete buttons. Each one opens a dialog."""
    nothing_selected = selected_product is None

    if st.button("Add product", icon=":material/add:", type="primary"):
        add_product_dialog()
    if st.button("Edit", icon=":material/edit:", disabled=nothing_selected):
        edit_product_dialog(selected_product)
    if st.button("Delete", icon=":material/delete:", disabled=nothing_selected):
        delete_product_dialog(selected_product)


def show_products():
    """Products page: view, add, edit and delete products."""
    show_flash_message()
    products = inventory.get_products()

    st.title("Products")
    st.caption(
        f"{len(products)} products in the catalog. Select a row to edit or delete it."
    )

    # The buttons sit above the table but depend on the row selected in it,
    # so their space is reserved here and filled in after the table is drawn.
    actions = st.container(horizontal=True)

    selected_product = show_products_table(products)
    with actions:
        show_product_actions(selected_product)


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
