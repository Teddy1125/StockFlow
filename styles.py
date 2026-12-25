"""Visual styling for StockFlow.

Colors, CSS and small HTML building blocks live here so that app.py
can focus on what each page shows rather than how it looks.
"""

import base64

import streamlit as st

# Brand palette
PRIMARY_BLUE = "#2563EB"
NAVY = "#0F172A"
GREEN = "#16A34A"
ORANGE = "#EA580C"
RED = "#DC2626"

# Text and background color for each inventory status badge.
STATUS_COLORS = {
    "In Stock": {"text": "#15803D", "background": "#DCFCE7"},
    "Low Stock": {"text": "#C2410C", "background": "#FFEDD5"},
    "Out of Stock": {"text": "#B91C1C", "background": "#FEE2E2"},
}

# Simple line icons (Feather icon set, MIT license).
ICONS = {
    "box": (
        '<path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8'
        'a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/>'
        '<polyline points="3.27 6.96 12 12.01 20.73 6.96"/>'
        '<line x1="12" y1="22.08" x2="12" y2="12"/>'
    ),
    "layers": (
        '<polygon points="12 2 2 7 12 12 22 7 12 2"/>'
        '<polyline points="2 17 12 22 22 17"/>'
        '<polyline points="2 12 12 17 22 12"/>'
    ),
    "dollar": (
        '<line x1="12" y1="1" x2="12" y2="23"/>'
        '<path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>'
    ),
    "alert": (
        '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3'
        'L13.71 3.86a2 2 0 0 0-3.42 0z"/>'
        '<line x1="12" y1="9" x2="12" y2="13"/>'
        '<line x1="12" y1="17" x2="12.01" y2="17"/>'
    ),
}

APP_CSS = """
<style>
/* Page layout */
.block-container {
    padding: 2.5rem 3rem 3rem 3rem;
    max-width: 1400px;
}
h1 {
    font-size: 1.85rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em;
    padding-bottom: 0.25rem !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #0F172A;
    border-right: 1px solid #1E293B;
}
.brand {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.25rem 0 1.5rem 0;
}
.brand-mark {
    width: 40px;
    height: 40px;
    border-radius: 10px;
    background: #2563EB;
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.brand-mark img, .kpi-icon img {
    display: block;
}
.brand-name {
    color: #FFFFFF;
    font-size: 1.2rem;
    font-weight: 700;
    line-height: 1.2;
}
.brand-tagline {
    color: #94A3B8;
    font-size: 0.78rem;
}
.sidebar-heading {
    color: #64748B;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0 0 0.25rem 0.25rem;
}
.sidebar-footer {
    color: #64748B;
    font-size: 0.75rem;
    border-top: 1px solid #1E293B;
    margin-top: 1.5rem;
    padding: 1rem 0.25rem 0 0.25rem;
    line-height: 1.6;
}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] {
    border-radius: 8px;
    padding: 0.55rem 0.75rem;
}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] p {
    font-size: 0.95rem;
}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover {
    background-color: #1E293B;
}

/* KPI cards */
.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
    padding: 1.25rem;
    overflow: hidden;
}
.kpi-icon {
    width: 42px;
    height: 42px;
    border-radius: 11px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 0.9rem;
}
/* Text stays on one line so all four cards keep the same height. */
.kpi-label, .kpi-value, .kpi-note {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.kpi-label {
    color: #64748B;
    font-size: 0.85rem;
    font-weight: 500;
}
.kpi-value {
    color: #0F172A;
    font-size: 1.6rem;
    font-weight: 700;
    line-height: 1.35;
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
}
.kpi-note {
    color: #94A3B8;
    font-size: 0.78rem;
}
</style>
"""


def apply_styles():
    """Add the StockFlow stylesheet to the current page."""
    st.html(APP_CSS)


def highlight_active_page(page):
    """Give the current page's sidebar link the blue accent color."""
    link = f'[data-testid="stSidebar"] a[href="{page.url_path}"]'
    st.html(
        f"""
        <style>
        {link}, {link}:hover {{ background-color: {PRIMARY_BLUE}; }}
        {link} p, {link} span {{ color: #FFFFFF; }}
        </style>
        """
    )


def icon_image(name, color, size=22):
    """Return an icon as an <img> tag drawn in the given color.

    Streamlit removes raw <svg> tags from custom HTML for safety, so the
    icon is embedded as an image instead.
    """
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'
    )
    encoded = base64.b64encode(svg.encode()).decode()
    return (
        f'<img src="data:image/svg+xml;base64,{encoded}" '
        f'width="{size}" height="{size}" alt="">'
    )


def sidebar_brand():
    """Show the StockFlow logo and name at the top of the sidebar."""
    st.html(
        f"""
        <div class="brand">
            <div class="brand-mark">{icon_image("box", "#FFFFFF")}</div>
            <div>
                <div class="brand-name">StockFlow</div>
                <div class="brand-tagline">Inventory Management</div>
            </div>
        </div>
        <div class="sidebar-heading">Menu</div>
        """
    )


def sidebar_footer(text):
    """Show a small note at the bottom of the sidebar navigation."""
    st.html(f'<div class="sidebar-footer">{text}</div>')


def kpi_card(label, value, note, icon, color):
    """Show one dashboard metric as a rounded card with a colored icon."""
    st.html(
        f"""
        <div class="kpi-card">
            <div class="kpi-icon" style="background: {color}1A;">
                {icon_image(icon, color)}
            </div>
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """
    )


def status_cell_style(status):
    """Return the table cell CSS for an inventory status value."""
    colors = STATUS_COLORS.get(status)
    if colors is None:
        return ""
    return (
        f"color: {colors['text']}; "
        f"background-color: {colors['background']}; "
        "font-weight: 600;"
    )
