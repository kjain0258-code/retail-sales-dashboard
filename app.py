
import streamlit as st
import pandas as pd
import plotly.express as px
import random

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Retail Sales Analytics",
    page_icon="📊",
    layout="wide"
)

# ---------------- SAMPLE DATA ----------------

@st.cache_data
def create_data():
    random.seed(42)

    products = {
        "T-Shirt": ("Clothing", 500, 280),
        "Jeans": ("Clothing", 1200, 700),
        "Jacket": ("Clothing", 2000, 1250),
        "Sneakers": ("Footwear", 1800, 1100),
        "Sandals": ("Footwear", 800, 450),
        "Handbag": ("Accessories", 1500, 850),
        "Watch": ("Accessories", 2200, 1400),
        "Headphones": ("Electronics", 2500, 1700),
        "Smartphone": ("Electronics", 12000, 9500),
        "Backpack": ("Accessories", 1000, 550)
    }

    regions = ["North", "South", "East", "West", "Central"]
    channels = ["Online", "In-store"]

    rows = []

    for i in range(600):
        product = random.choice(list(products.keys()))
        category, price, cost = products[product]
        units = random.randint(1, 8)
        selling_price = round(price * random.uniform(0.90, 1.10), 2)

        rows.append({
            "Order ID": f"ORD-{1001+i}",
            "Date": pd.Timestamp("2025-01-01")
                    + pd.Timedelta(days=random.randint(0, 364)),
            "Product": product,
            "Category": category,
            "Region": random.choice(regions),
            "Channel": random.choice(channels),
            "Units Sold": units,
            "Unit Price": selling_price,
            "Revenue": round(units * selling_price, 2),
            "Cost": round(units * cost, 2),
            "Profit": round(units * (selling_price-cost), 2)
        })

    df = pd.DataFrame(rows)
    return df


df = create_data()

# ---------------- CLEAN DATA ----------------

df = df.drop_duplicates(subset=["Order ID"])
df["Date"] = pd.to_datetime(df["Date"])
df = df.dropna(subset=["Revenue", "Profit", "Date"])

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}
.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #172554;
}
.subtitle {
    color: #64748b;
    font-size: 15px;
}
div[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
}
div[data-testid="stMetricLabel"] {
    color: #64748b;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">📊 Retail Sales Analytics Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Business Performance | Sales | Profit | Product Analysis</div>',
    unsafe_allow_html=True
)

st.caption("DEMO PROJECT • SYNTHETIC SAMPLE DATA • JANUARY–DECEMBER 2025")

st.divider()

# ---------------- SIDEBAR FILTERS ----------------

st.sidebar.title("🎯 Dashboard Filters")
st.sidebar.write("Customize your analysis below.")

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(df["Date"].min().date(), df["Date"].max().date()),
    min_value=df["Date"].min().date(),
    max_value=df["Date"].max().date()
)

selected_regions = st.sidebar.multiselect(
    "Select Region",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique())
)

selected_categories = st.sidebar.multiselect(
    "Select Category",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)

selected_channels = st.sidebar.multiselect(
    "Select Sales Channel",
    options=sorted(df["Channel"].unique()),
    default=sorted(df["Channel"].unique())
)

# ---------------- FILTER DATA ----------------

filtered_df = df.copy()

if len(date_range) == 2:
    filtered_df = filtered_df[
        (filtered_df["Date"].dt.date >= date_range[0]) &
        (filtered_df["Date"].dt.date <= date_range[1])
    ]

filtered_df = filtered_df[
    (filtered_df["Region"].isin(selected_regions)) &
    (filtered_df["Category"].isin(selected_categories)) &
    (filtered_df["Channel"].isin(selected_channels))
]

if filtered_df.empty:
    st.warning("No data available for the selected filters. Please change your selection.")
    st.stop()

# ---------------- KEY PERFORMANCE INDICATORS ----------------

total_revenue = filtered_df["Revenue"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order ID"].nunique()
total_units = filtered_df["Units Sold"].sum()

profit_margin = (
    (total_profit / total_revenue) * 100
    if total_revenue != 0 else 0
)

st.subheader("📌 Key Performance Indicators")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Revenue", f"₹{total_revenue:,.0f}")
c2.metric("Total Profit", f"₹{total_profit:,.0f}")
c3.metric("Total Orders", f"{total_orders:,}")
c4.metric("Units Sold", f"{total_units:,}")
c5.metric("Profit Margin", f"{profit_margin:.1f}%")

st.divider()

# ---------------- SALES TREND ----------------

st.subheader("📈 Sales Performance Over Time")

monthly = (
    filtered_df.set_index("Date")
    .resample("ME")
    .agg(Revenue=("Revenue", "sum"), Profit=("Profit", "sum"))
    .reset_index()
)

fig_trend = px.line(
    monthly,
    x="Date",
    y=["Revenue", "Profit"],
    markers=True,
    title="Monthly Revenue and Profit Trend",
    labels={"value": "Amount (₹)", "Date": "Month", "variable": "Metric"}
)

fig_trend.update_layout(
    template="plotly_white",
    hovermode="x unified",
    legend_title="Performance"
)

st.plotly_chart(fig_trend, use_container_width=True)

# ---------------- CATEGORY AND REGION ANALYSIS ----------------

st.subheader("📊 Product and Regional Analysis")

col1, col2 = st.columns(2)

with col1:
    category_sales = (
        filtered_df.groupby("Category", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
    )

    fig_category = px.bar(
        category_sales,
        x="Category",
        y="Revenue",
        color="Category",
        title="Revenue by Product Category",
        text_auto=".2s"
    )

    fig_category.update_layout(template="plotly_white")
    st.plotly_chart(fig_category, use_container_width=True)

with col2:
    region_sales = (
        filtered_df.groupby("Region", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
    )

    fig_region = px.pie(
        region_sales,
        names="Region",
        values="Revenue",
        hole=0.5,
        title="Revenue Contribution by Region"
    )

    fig_region.update_layout(template="plotly_white")
    st.plotly_chart(fig_region, use_container_width=True)

# ---------------- TOP PRODUCTS ----------------

st.subheader("🏆 Top Performing Products")

product_sales = (
    filtered_df.groupby("Product", as_index=False)
    .agg(
        Revenue=("Revenue", "sum"),
        Profit=("Profit", "sum"),
        Units=("Units Sold", "sum")
    )
    .sort_values("Revenue", ascending=False)
)

fig_products = px.bar(
    product_sales.head(7),
    x="Revenue",
    y="Product",
    orientation="h",
    color="Revenue",
    title="Top 7 Products by Revenue",
    text_auto=".2s"
)

fig_products.update_layout(
    template="plotly_white",
    yaxis={"categoryorder": "total ascending"}
)

st.plotly_chart(fig_products, use_container_width=True)

# ---------------- SALES CHANNEL ANALYSIS ----------------

st.subheader("🛒 Sales Channel Performance")

channel_sales = (
    filtered_df.groupby("Channel", as_index=False)["Revenue"]
    .sum()
)

fig_channel = px.bar(
    channel_sales,
    x="Channel",
    y="Revenue",
    color="Channel",
    title="Online vs In-store Revenue",
    text_auto=".2s"
)

fig_channel.update_layout(template="plotly_white")
st.plotly_chart(fig_channel, use_container_width=True)

# ---------------- BUSINESS INSIGHTS ----------------

st.divider()
st.subheader("💡 Business Insights")

best_product = product_sales.iloc[0]
best_category = category_sales.iloc[0]
best_region = region_sales.iloc[0]

insight1 = (
    f"{best_product['Product']} is the highest revenue-generating "
    f"product with ₹{best_product['Revenue']:,.0f} in sales."
)

insight2 = (
    f"{best_category['Category']} is the leading category, "
    f"contributing ₹{best_category['Revenue']:,.0f} in revenue."
)

insight3 = (
    f"{best_region['Region']} is the top-performing region "
    f"with ₹{best_region['Revenue']:,.0f} in revenue."
)

st.info("1. " + insight1)
st.info("2. " + insight2)
st.info("3. " + insight3)

# ---------------- DETAILED DATA TABLE ----------------

st.divider()
st.subheader("📋 Detailed Sales Records")

st.write(f"Showing {len(filtered_df):,} records based on selected filters.")

st.dataframe(
    filtered_df.sort_values("Date", ascending=False),
    use_container_width=True,
    hide_index=True
)

# ---------------- DOWNLOAD DATA ----------------

csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Sales Data",
    data=csv,
    file_name="retail_sales_report.csv",
    mime="text/csv"
)

# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Retail Sales Analytics Dashboard | Built with Python, "
    "Streamlit, Pandas and Plotly"
)

st.caption(
    "Note: This project uses randomly generated synthetic data "
    "for educational and demonstration purposes."
    
)
