
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Sari-Sari Store Dashboard",
    page_icon="🛒",
    layout="wide"
)

st.title("Sari-Sari Store Daily Sales Performance")

st.caption(
    "Descriptive Analysis | La Fortuna, Veruela, "
    "Agusan del Sur | August–November 2026"
)

@st.cache_data
def load_data():
    path = Path(__file__).parent / "sales_data.csv"
    data = pd.read_csv(path)
    data["Date"] = pd.to_datetime(data["Date"])
    return data.sort_values("Date")

df = load_data()

month_order = [
    "August", "September", "October", "November"
]

st.sidebar.header("Dashboard Filters")

selected_months = st.sidebar.multiselect(
    "Select Month",
    month_order,
    default=month_order
)

data = df[df["Month"].isin(selected_months)].copy()

if data.empty:
    st.warning("Please select at least one month.")
    st.stop()


df = load_data()

# Month filter
month_order = [
    "August",
    "September",
    "October",
    "November"
]

# Ensure Month column is properly formatted
df["Month"] = df["Month"].astype(str).str.strip().str.title()

# Get months that actually exist in the dataset
available_months = [
    month for month in month_order
    if month in df["Month"].unique()
]

st.sidebar.header("Dashboard Filters")

if not available_months:
    st.error(
        "No available months found. "
        "Please check the Month column in sales_data.csv."
    )
    st.stop()

selected_months = st.sidebar.multiselect(
    "Select Month",
    options=available_months,
    default=available_months,
    key="month_filter",
    placeholder="Choose month..."
)

if not selected_months:
    st.warning("Please select at least one month.")
    st.stop()

# Filter records based on selected months
data = df[
    df["Month"].isin(selected_months)
].copy()

if data.empty:
    st.warning("No sales records found for the selected month.")
    st.stop()

# KEY PERFORMANCE INDICATORS
st.subheader("Overall Sales Performance")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Sales",
    f"₱{data['Sales'].sum():,.2f}"
)

c2.metric(
    "Total Collected",
    f"₱{data['Total'].sum():,.2f}"
)

c3.metric(
    "Total Profit (Sobra)",
    f"₱{data['Sobra'].sum():,.2f}"
)

c4.metric(
    "Average Daily Sales",
    f"₱{data['Sales'].mean():,.2f}"
)

st.divider()

# DAILY SALES TREND
st.subheader("Daily Sales Trend")

fig = px.line(
    data,
    x="Date",
    y="Sales",
    markers=True,
    title="Daily Sales Performance"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# FINANCIAL COMPARISON
st.subheader("Financial Records Comparison")

melted = data.melt(
    id_vars=["Date"],
    value_vars=["Sales", "Total", "Sobra"],
    var_name="Category",
    value_name="Amount"
)

fig2 = px.line(
    melted,
    x="Date",
    y="Amount",
    color="Category",
    markers=True,
    title="Daily Sales, Total Collected, and Profit"
)

st.plotly_chart(
    fig2,
    use_container_width=True
)

# MONTHLY PERFORMANCE
st.subheader("Monthly Performance Summary")

monthly = (
    data.groupby("Month")
    .agg(
        Total_Sales=("Sales", "sum"),
        Total_Collected=("Total", "sum"),
        Total_Profit=("Sobra", "sum"),
        Recorded_Days=("Date", "count")
    )
    .reindex(month_order)
    .dropna(how="all")
    .reset_index()
)

st.dataframe(
    monthly,
    use_container_width=True,
    hide_index=True
)

fig3 = px.bar(
    monthly,
    x="Month",
    y="Total_Sales",
    text_auto=True,
    title="Monthly Total Sales Comparison"
)

st.plotly_chart(
    fig3,
    use_container_width=True
)

# HIGHEST AND LOWEST SALES
st.subheader("Highest and Lowest Recorded Sales")

highest = data.loc[data["Sales"].idxmax()]
lowest = data.loc[data["Sales"].idxmin()]

a, b = st.columns(2)

a.metric(
    "Highest Sales",
    f"₱{highest['Sales']:,.2f}",
    highest["Date"].strftime("%B %d, %Y")
)

b.metric(
    "Lowest Sales",
    f"₱{lowest['Sales']:,.2f}",
    lowest["Date"].strftime("%B %d, %Y")
)

# DAILY RECORDS
st.subheader("Daily Financial Records")

display_data = data.copy()
display_data["Date"] = display_data["Date"].dt.strftime(
    "%B %d, %Y"
)

st.dataframe(
    display_data,
    use_container_width=True,
    hide_index=True
)

# DOWNLOAD FILTERED RECORDS
csv_data = data.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Sales Records",
    data=csv_data,
    file_name="filtered_sales_records.csv",
    mime="text/csv"
)

st.caption(
    "Note: Sobra is treated as recorded profit. "
    "No expenses or additional accounting values are inferred."
)
