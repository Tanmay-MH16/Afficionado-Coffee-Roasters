import streamlit as st
import pandas as pd
import plotly.express as px
import streamlit.components.v1 as components

from dashboard_utils import (
    load_data,
    apply_filters,
    money,
    build_insights,
    BASE_DIR
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Afficionado | Coffee Intelligence",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# BRAND THEME
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --ink:#29251F;
    --cream:#F4EFE5;
    --paper:#FBF8F1;
    --muted:#82796B;
    --gold:#A68A5B;
    --line:#DED5C7;
}

.stApp {
    background:var(--cream);
    color:var(--ink);
}

header[data-testid="stHeader"] {
    background:rgba(244,239,229,.92);
}

.block-container {
    padding-top:1.4rem;
    max-width:1500px;
}

[data-testid="stSidebar"] {
    background:#171717;
    border-right:1px solid #38332D;
}

[data-testid="stSidebar"] * {
    color:#F4EBDD !important;
}

[data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
    color:#D3C7B5 !important;
}

.brandbar {
    background:#171717;
    padding:18px 24px 12px;
    border-radius:14px;
    text-align:center;
    margin-bottom:24px;
    box-shadow:0 8px 24px rgba(30,25,18,.12);
}

.brandbar img {
    width:245px;
    max-width:70%;
    height:auto;
}

.eyebrow {
    font-family:'DM Sans',sans-serif;
    text-transform:uppercase;
    letter-spacing:.22em;
    font-size:.68rem;
    color:#8B7A5E;
    font-weight:700;
}

h1,h2,h3 {
    font-family:'Playfair Display',Georgia,serif !important;
    color:#29251F !important;
}

.page-title {
    font-family:'Playfair Display',Georgia,serif;
    font-size:2.3rem;
    font-weight:600;
    line-height:1.1;
    margin:.15rem 0 .45rem;
}

.subtitle {
    color:#756D62;
    font-size:.94rem;
    margin-bottom:1.3rem;
}

.kpi {
    background:#FBF8F1;
    border:1px solid #DED5C7;
    border-radius:13px;
    padding:17px 19px;
    min-height:112px;
    box-shadow:0 3px 12px rgba(40,30,20,.035);
}

.kpi-label {
    color:#81786C;
    font-size:.72rem;
    letter-spacing:.12em;
    text-transform:uppercase;
    font-weight:700;
}

.kpi-value {
    font-family:'Playfair Display',Georgia,serif;
    font-size:1.8rem;
    color:#29251F;
    margin-top:7px;
}

.kpi-note {
    font-size:.76rem;
    color:#928675;
    margin-top:2px;
}

.panel {
    background:#FBF8F1;
    border:1px solid #DED5C7;
    border-radius:14px;
    padding:18px 20px;
    margin-bottom:14px;
}

div[data-testid="stPlotlyChart"] {
    background:#FBF8F1;
    border:1px solid #DED5C7;
    border-radius:12px;
    padding:8px;
}

.stButton>button,
.stDownloadButton>button {
    border-radius:24px;
    border:1px solid #29251F;
    background:#29251F;
    color:#F4EFE5;
    padding:.5rem 1rem;
}

.stButton>button:hover,
.stDownloadButton>button:hover {
    background:#A68A5B;
    border-color:#A68A5B;
    color:white;
}

hr {
    border-color:#DED5C7;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# REUSABLE FUNCTIONS
# --------------------------------------------------

def money_local(x):
    return f"${x:,.2f}"


def heading(kicker, title, subtitle):
    st.markdown(
        f'<div class="eyebrow">{kicker}</div>'
        f'<div class="page-title">{title}</div>'
        f'<div class="subtitle">{subtitle}</div>',
        unsafe_allow_html=True
    )


def kpi(label, value, note=""):
    st.markdown(
        f'<div class="kpi">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-note">{note}</div>'
        f'</div>',
        unsafe_allow_html=True
    )


def polish(fig, height=360):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=18, r=18, t=35, b=18),
        paper_bgcolor="#FBF8F1",
        plot_bgcolor="#FBF8F1",
        font=dict(
            family="DM Sans, sans-serif",
            color="#29251F",
            size=12
        ),
        title_font=dict(
            family="Playfair Display, Georgia, serif",
            size=17,
            color="#29251F"
        ),
        legend_title_text="",
        hoverlabel=dict(
            bgcolor="#29251F",
            font_color="#F4EFE5"
        )
    )

    fig.update_xaxes(
        showgrid=False,
        linecolor="#DED5C7"
    )

    fig.update_yaxes(
        gridcolor="#E9E1D5",
        zerolinecolor="#DED5C7"
    )

    return fig


def render_chart(fig, use_container_width=True):
    st.plotly_chart(
        fig,
        width="stretch",
        config={
            "scrollZoom": True,
            "displayModeBar": True
        }
    )


# --------------------------------------------------
# SIDEBAR AND GLOBAL FILTERS
# --------------------------------------------------

with st.sidebar:

    st.markdown("## A F F I C I O N A D O")
    st.caption("COFFEE ROASTERS  /  ANALYTICS")
    st.markdown("---")

    page = st.radio(
        "EXPLORE",
        [
            "Overview",
            "Sales Trends",
            "Time of Day",
            "Store Performance",
            "Product Intelligence",
            "Data Explorer",
            "Methodology"
        ],
        format_func=lambda x: {
            "Overview": "⌂  Overview",
            "Sales Trends": "↗  Sales Trends",
            "Time of Day": "◷  Time of Day",
            "Store Performance": "⌖  Store Performance",
            "Product Intelligence": "◈  Product Intelligence",
            "Data Explorer": "▤  Data Explorer",
            "Methodology": "ⓘ  Methodology"
        }[x]
    )

    st.markdown("---")
    st.markdown("### GLOBAL FILTERS")

    uploaded = st.file_uploader(
        "Replace source workbook (optional)",
        type=["xlsx"]
    )

    try:
        raw = load_data(uploaded)

    except Exception as e:
        st.error(f"Unable to load data: {e}")
        st.stop()

    stores_all = sorted(
        raw["store_location"].dropna().unique()
    )

    cats_all = sorted(
        raw["product_category"].dropna().unique()
    )

    selected_stores = st.multiselect(
        "Store location",
        stores_all,
        default=stores_all
    )

    selected_cats = st.multiselect(
        "Product category",
        cats_all,
        default=cats_all
    )

    product_all = sorted(
        raw[
            raw["product_category"].isin(selected_cats)
        ]["product_type"].dropna().unique()
    )

    selected_products = st.multiselect(
        "Product type",
        product_all,
        default=product_all
    )

    hour_range = st.slider(
        "Transaction hour",
        0,
        23,
        (0, 23)
    )

    st.caption("Filters apply across all analysis pages.")


# --------------------------------------------------
# DETECT PAGE CHANGE
# --------------------------------------------------

previous_page = st.session_state.get("_previous_page")

page_changed = (
    previous_page is not None
    and previous_page != page
)

st.session_state["_previous_page"] = page


# --------------------------------------------------
# FILTERED DATA
# --------------------------------------------------

data = apply_filters(
    raw,
    selected_stores,
    selected_cats,
    selected_products,
    hour_range
)


# --------------------------------------------------
# BRAND LOGO
# --------------------------------------------------

logo_svg = (
    BASE_DIR / "assets" / "afficionado_logo.svg"
).read_text(encoding="utf-8")

logo_b64 = __import__("base64").b64encode(
    logo_svg.encode("utf-8")
).decode("ascii")

st.markdown(
    f'<div class="brandbar">'
    f'<img src="data:image/svg+xml;base64,{logo_b64}" '
    f'alt="Afficionado Coffee Roasters">'
    f'</div>',
    unsafe_allow_html=True
)


# ==================================================
# PAGE 1: OVERVIEW
# ==================================================

if page == "Overview":

    heading(
        "Coffee intelligence / 2025",
        "Sales at a glance",
        "A transaction-level view of sales performance across Afficionado Coffee Roasters locations."
    )

    if data.empty:
        st.warning("No records match the selected filters.")
        st.stop()

    rev = data.revenue.sum()
    tx = len(data)
    units = data.transaction_qty.sum()
    avg = rev / tx if tx else 0

    c = st.columns(4)

    with c[0]:
        kpi("Total revenue", money_local(rev), "Quantity × unit price")

    with c[1]:
        kpi("Transactions", f"{tx:,}", "Rows in the filtered dataset")

    with c[2]:
        kpi("Units sold", f"{units:,}", "Sum of transaction quantity")

    with c[3]:
        kpi("Revenue / transaction", money_local(avg), "Average transaction value")

    st.markdown("")

    left, right = st.columns([1.5, 1])

    with left:
        byhour = data.groupby(
            "hour",
            as_index=False
        ).agg(revenue=("revenue", "sum"))

        fig = px.area(
            byhour,
            x="hour",
            y="revenue",
            markers=True,
            title="Revenue distribution by transaction hour"
        )

        fig.update_traces(
            line_color="#29251F",
            fillcolor="rgba(166,138,91,.20)",
            marker_color="#A68A5B"
        )

        render_chart(polish(fig), use_container_width=True)

    with right:
        bycat = data.groupby(
            "product_category",
            as_index=False
        ).revenue.sum().sort_values(
            "revenue",
            ascending=True
        )

        fig = px.bar(
            bycat,
            x="revenue",
            y="product_category",
            orientation="h",
            title="Revenue by category",
            color_discrete_sequence=["#A68A5B"]
        )

        render_chart(polish(fig), use_container_width=True)

    st.subheader("What the selected data says")

    for insight in build_insights(data):
        st.markdown(f"- {insight}")

    st.caption(
        "Revenue is calculated as transaction_qty × unit_price. "
        "This is sales value, not profit."
    )


# ==================================================
# PAGE 2: SALES TRENDS
# ==================================================

elif page == "Sales Trends":

    heading(
        "Performance / Revenue",
        "Sales trends",
        "Explore hourly revenue, transaction volume and sales distribution. "
        "The supplied workbook contains the year 2025 but no calendar date."
    )

    if data.empty:
        st.warning("No records match the selected filters.")
        st.stop()

    h = data.groupby(
        "hour",
        as_index=False
    ).agg(
        revenue=("revenue", "sum"),
        transactions=("transaction_id", "count"),
        units=("transaction_qty", "sum")
    )

    a, b = st.columns(2)

    with a:
        f = px.line(
            h,
            x="hour",
            y="revenue",
            markers=True,
            title="Hourly revenue"
        )

        f.update_traces(
            line_color="#29251F",
            marker_color="#A68A5B",
            line_width=3
        )

        render_chart(polish(f), use_container_width=True)

    with b:
        f = px.bar(
            h,
            x="hour",
            y="transactions",
            title="Transaction count by hour",
            color_discrete_sequence=["#A68A5B"]
        )

        render_chart(polish(f), use_container_width=True)

    f = px.bar(
        h,
        x="hour",
        y="units",
        title="Units sold by hour",
        color_discrete_sequence=["#74634A"]
    )

    render_chart(polish(f, 320), use_container_width=True)

    st.info(
        "Daily, weekly, monthly and year-over-year trend charts are not "
        "possible from this workbook because it does not contain a "
        "transaction date. The year column is 2025 for every record."
    )


# ==================================================
# PAGE 3: TIME OF DAY
# ==================================================

elif page == "Time of Day":

    heading(
        "Demand patterns / Intraday",
        "Time-of-day demand",
        "Compare revenue and transaction volume across hours and broad dayparts."
    )

    if data.empty:
        st.warning("No records match the selected filters.")
        st.stop()

    h = data.groupby(
        "hour",
        as_index=False
    ).agg(
        revenue=("revenue", "sum"),
        transactions=("transaction_id", "count")
    )

    f = px.bar(
        h,
        x="hour",
        y="revenue",
        title="Revenue by hour",
        color="revenue",
        color_continuous_scale=[
            "#E7DCC9",
            "#A68A5B",
            "#29251F"
        ]
    )

    render_chart(polish(f), use_container_width=True)

    p = data.groupby(
        "time_period",
        observed=False,
        as_index=False
    ).agg(
        revenue=("revenue", "sum"),
        transactions=("transaction_id", "count"),
        units=("transaction_qty", "sum")
    )

    p = p.dropna(subset=["time_period"])

    a, b = st.columns(2)

    with a:
        render_chart(
            polish(
                px.bar(
                    p,
                    x="time_period",
                    y="revenue",
                    title="Revenue by daypart",
                    color_discrete_sequence=["#A68A5B"]
                )
            ),
            use_container_width=True
        )

    with b:
        render_chart(
            polish(
                px.bar(
                    p,
                    x="time_period",
                    y="transactions",
                    title="Transactions by daypart",
                    color_discrete_sequence=["#29251F"]
                )
            ),
            use_container_width=True
        )

    st.dataframe(
        p,
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "Daypart boundaries are analytical groupings used in this dashboard: "
        "morning 00–10, midday 11–14, afternoon 15–18, evening 19–23."
    )


# ==================================================
# PAGE 4: STORE PERFORMANCE
# ==================================================

elif page == "Store Performance":

    heading(
        "Locations / Comparison",
        "Store performance",
        "Compare transaction activity and sales value across the locations present in the workbook."
    )

    if data.empty:
        st.warning("No records match the selected filters.")
        st.stop()

    s = data.groupby(
        "store_location",
        as_index=False
    ).agg(
        revenue=("revenue", "sum"),
        transactions=("transaction_id", "count"),
        units=("transaction_qty", "sum"),
        avg_unit_price=("unit_price", "mean")
    )

    a, b = st.columns(2)

    with a:
        render_chart(
            polish(
                px.bar(
                    s.sort_values("revenue"),
                    x="revenue",
                    y="store_location",
                    orientation="h",
                    title="Revenue by store",
                    color_discrete_sequence=["#A68A5B"]
                )
            ),
            use_container_width=True
        )

    with b:
        render_chart(
            polish(
                px.bar(
                    s,
                    x="store_location",
                    y="transactions",
                    title="Transactions by store",
                    color_discrete_sequence=["#29251F"]
                )
            ),
            use_container_width=True
        )

    st.dataframe(
        s.style.format({
            "revenue": "${:,.2f}",
            "avg_unit_price": "${:,.2f}"
        }),
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "Revenue comparison is based on transaction quantity multiplied "
        "by unit price; it does not account for store operating costs."
    )


# ==================================================
# PAGE 5: PRODUCT INTELLIGENCE
# ==================================================

elif page == "Product Intelligence":

    heading(
        "Merchandise / Mix",
        "Product intelligence",
        "Understand category, product-type and product-detail contribution."
    )

    if data.empty:
        st.warning("No records match the selected filters.")
        st.stop()

    a, b = st.columns(2)

    cat = data.groupby(
        "product_category",
        as_index=False
    ).agg(
        revenue=("revenue", "sum"),
        units=("transaction_qty", "sum"),
        transactions=("transaction_id", "count")
    ).sort_values(
        "revenue",
        ascending=False
    )

    typ = data.groupby(
        "product_type",
        as_index=False
    ).agg(
        revenue=("revenue", "sum"),
        units=("transaction_qty", "sum")
    ).sort_values(
        "revenue",
        ascending=False
    ).head(15)

    with a:
        render_chart(
            polish(
                px.pie(
                    cat,
                    names="product_category",
                    values="revenue",
                    hole=.58,
                    title="Revenue mix by category"
                )
            ),
            use_container_width=True
        )

    with b:
        render_chart(
            polish(
                px.bar(
                    typ.sort_values("revenue"),
                    x="revenue",
                    y="product_type",
                    orientation="h",
                    title="Top 15 product types by revenue",
                    color_discrete_sequence=["#A68A5B"]
                ),
                430
            ),
            use_container_width=True
        )

    detail = data.groupby(
        ["product_category", "product_type", "product_detail"],
        as_index=False
    ).agg(
        revenue=("revenue", "sum"),
        units=("transaction_qty", "sum"),
        transactions=("transaction_id", "count")
    ).sort_values(
        "revenue",
        ascending=False
    )

    st.subheader("Product detail drill-down")

    st.dataframe(
        detail.head(100).style.format({
            "revenue": "${:,.2f}"
        }),
        hide_index=True,
        use_container_width=True
    )

    st.download_button(
        "Download product breakdown CSV",
        detail.to_csv(index=False).encode("utf-8"),
        "afficionado_product_breakdown.csv",
        "text/csv"
    )


# ==================================================
# PAGE 6: DATA EXPLORER
# ==================================================

elif page == "Data Explorer":

    heading(
        "Dataset / Transactions",
        "Explore the source records",
        "Filter the supplied transaction table and export the records currently in view."
    )

    st.markdown(
        f"**{len(data):,}** matching transactions · "
        f"**{len(raw):,}** source transactions"
    )

    cols = [
        "transaction_id",
        "year",
        "transaction_time",
        "hour",
        "transaction_qty",
        "store_id",
        "store_location",
        "product_id",
        "unit_price",
        "revenue",
        "product_category",
        "product_type",
        "product_detail"
    ]

    st.dataframe(
        data[cols],
        use_container_width=True,
        hide_index=True,
        height=520
    )

    st.download_button(
        "Download filtered transactions CSV",
        data[cols].to_csv(index=False).encode("utf-8"),
        "afficionado_filtered_transactions.csv",
        "text/csv"
    )


# ==================================================
# PAGE 7: METHODOLOGY
# ==================================================

elif page == "Methodology":

    heading(
        "Project / Documentation",
        "Methodology & data notes",
        "Implementation follows the supplied project brief and the fields present in the supplied workbook."
    )

    st.subheader("Dataset profile")

    st.write(
        "Workbook: Afficionado Coffee Roasters.xlsx · "
        "Sheet: Transactions · 149,116 rows · 11 source columns."
    )

    st.write(
        "The source records cover year 2025 and include transaction time, "
        "quantity, store, product and unit price fields."
    )

    st.subheader("Analytical workflow")

    workflow = [
        "Load the transaction workbook and validate required fields.",
        "Check missing values, duplicate transaction IDs and data types.",
        "Parse transaction_time and derive hour of day.",
        "Calculate transaction revenue as transaction_qty × unit_price.",
        "Aggregate revenue, transaction counts and units by hour, store and product.",
        "Compare hourly demand and daypart patterns; present filters and exports."
    ]

    for item in workflow:
        st.markdown(f"- {item}")

    st.subheader("Important source limitation")

    st.warning(
        "The workbook has a year column but no transaction date, "
        "calendar date, weekday or day-of-week field. Therefore "
        "weekday/weekend comparisons, busiest/slowest days, "
        "daily/weekly trends and date-based seasonality cannot "
        "be calculated reliably. No dates or weekdays are fabricated."
    )

    st.subheader("Interpretation")

    st.markdown(
        "- Revenue is a sales-value proxy, not gross profit or net profit.\n"
        "- Average unit price is not the same as average transaction value.\n"
        "- Hourly patterns describe recorded transactions only; they do not prove staffing requirements or store opening hours.\n"
        "- Any recommendations should be checked against operating schedules and other business context."
    )

    # Source columns table

    st.subheader("Source columns")

    column_descriptions = [
        "Unique transaction identifier",
        "Transaction year",
        "Time of transaction (HH:MM:SS)",
        "Quantity purchased",
        "Store identifier",
        "Physical store location",
        "Product identifier",
        "Price per unit",
        "Broad product group",
        "Product variant within category",
        "Detailed product attributes"
    ]

    column_table = pd.DataFrame({
        "Column": raw.columns
    })

    column_table["Meaning"] = column_table["Column"].map({
        col: desc
        for col, desc in zip(raw.columns, column_descriptions)
    }).fillna("Description not available")

    st.dataframe(
        column_table,
        hide_index=True,
        use_container_width=True
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.caption(
    "AFFICIONADO COFFEE ROASTERS  ·  "
    "SALES & TIME-BASED PERFORMANCE ANALYSIS  ·  "
    "SOURCE YEAR 2025"
)


# --------------------------------------------------
# PAGE SCROLL RESET
# Runs after the selected page content is rendered.
# --------------------------------------------------

if page_changed:

    components.html(
        """
        <script>
        const parentWindow = window.parent;
        const parentDocument = parentWindow.document;

        function resetDashboardScroll() {

            const selectors = [
                '[data-testid="stMain"]',
                '[data-testid="stAppViewContainer"]',
                'section.main'
            ];

            selectors.forEach(function(selector) {
                const element = parentDocument.querySelector(selector);

                if (element) {
                    element.scrollTop = 0;
                    element.scrollTo(0, 0);
                }
            });

            if (parentDocument.scrollingElement) {
                parentDocument.scrollingElement.scrollTop = 0;
            }

            parentWindow.scrollTo(0, 0);
        }

        resetDashboardScroll();

        requestAnimationFrame(function() {
            resetDashboardScroll();

            requestAnimationFrame(resetDashboardScroll);
        });

        setTimeout(resetDashboardScroll, 100);
        setTimeout(resetDashboardScroll, 300);
        </script>
        """,
        height=0
    )