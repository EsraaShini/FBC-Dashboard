import os
import pandas as pd
import streamlit as st 
import plotly.express as px

st.set_page_config(page_title="Superstore Dashboard", page_icon= "👑", layout ="wide")

# to read data
@st.cache_data
def load_data():
    df = pd.read_csv("SuperStoreOrders.csv")
    df["sales"] = pd.to_numeric(df["sales"].astype(str).str.replace(",", "", regex = False))
    df["order_date"] = pd.to_datetime(df["order_date"], dayfirst= True)
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    return df

df = load_data()

# title 
st.title("Superstore Dashboard 〽️")

#filters (Sidebar)
st.sidebar.header("Filters")
year = st.sidebar.multiselect(
    "Year", sorted(df["year"].unique()), default=[df["year"].max()] )
years_df = df[df["year"].isin(year)]
min_date = years_df["order_date"].min().date()
max_date = years_df["order_date"].max().date()

date_range = st.sidebar.date_input(
    "Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)

region = st.sidebar.multiselect(
    "Region", sorted(df["region"].unique()), default=sorted(df["region"].unique())
)
category = st.sidebar.multiselect(
    "Category", sorted(df["category"].unique()), default=sorted(df["category"].unique())
)

f = df[ 
    df["region"].isin(region) 
    & df["category"].isin(category)
    & df["year"].isin(year)
    & df["order_date"].between(pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1]))
]

current = f
if current.empty:
    st.warning("No data matches the selected filters. Try putting a new range.")
    st.stop()
start = pd.to_datetime(date_range[0])
end = pd.to_datetime(date_range[1])
span_days = (end - start).days + 1
prev_start = start - pd.Timedelta(days=span_days)
prev_end = start - pd.Timedelta(days=1)

previous = df[
    df["region"].isin(region)
    & df["category"].isin(category)
    & df["order_date"].between(prev_start, prev_end)
]

st.write(f"Rows after filtering: {len(f):,}")

#KPIs
def kpis(data):
    total_sales = data["sales"].sum()
    total_profit = data["profit"].sum()
    total_orders = data["order_id"].nunique()
    total_quantity = data["quantity"].sum()
    margin = total_profit / total_sales * 100 if total_sales else 0
    return total_sales, total_profit, total_orders, total_quantity, margin

def pct_delta(cur, prev):
    if prev == 0:
        return None
    return f"{(cur - prev) / abs(prev):+.1%}"
#to make numbers shorter for display (everything has money)
def money(x):
    if abs(x) >= 1_000_000:
        return f"${x / 1_000_000:,.2f}M"
    if abs(x) >= 1_000:
        return f"${x / 1_000:,.1f}K"    
    return f"${x:,.0f}"
#to make numbers shorter for display (order, quantity)
def short(x):
    if abs(x) >= 1_000_000:
        return f"{x / 1_000_000:,.2f}M"
    if abs(x) >= 1_000:
        return f"{x / 1_000:,.1f}K"
    return f"{x:,.0f}"    
current = f
sales, profit, orders, quantity, profit_margin = kpis(current)
p_sales, p_profit, p_orders, p_quantity, p_margin = kpis(previous)
has_prev = not previous.empty

col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("Total Sales", money(sales), pct_delta(sales, p_sales) if has_prev else None)
with col2:
    st.metric("Total Profit", money(profit), pct_delta(profit, p_profit) if has_prev else None)
with col3:
    st.metric("Total Orders", short(orders), pct_delta(orders, p_orders) if has_prev else None)
with col4:
    st.metric("Total Quantity", short(quantity), pct_delta(quantity, p_quantity) if has_prev else None)
margin = profit / sales * 100 if sales else 0
with col5: 
    st.metric("Profit Margin", f"{margin:.1f}%", f"{(margin - p_margin):+.1f} pp" if has_prev else None,)     

# Charts
st.divider()
left, right = st.columns(2)
#Multi-line Chart
monthly = f.groupby("month")[["sales", "profit"]].sum().reset_index()
fig_trend = px.line(
    monthly, x="month", y=["sales", "profit"], markers=True,
    title="Monthly Sales & Profit Trend",
    labels={"value": "USD", "order_date": "Month", "variable": ""})
left.plotly_chart(fig_trend, use_container_width=True)
#Color-coded Bar Chart
def label(x):
    if x["profit"] < 0:
        return "Loss"
    else:
        return x["category"]
sub = f.groupby(["category", "sub_category"])["profit"].sum().reset_index().sort_values("profit")
sub["result"] = sub.apply(label, axis=1)
right.plotly_chart(
    px.bar(sub, x="profit", y="sub_category", orientation="h", title="Profit by Sub_Category",
    color="result", color_discrete_map={
        "Office Supplies": "#83C9FF",
        "Furniture": "#0068C9",
        "Technology": "#FFABAB",
         "Loss": "#E63946"},).update_layout(showlegend=False), use_container_width=True,)

left2, right2 = st.columns(2)
#Pie Chart
cat = f.groupby("category")["sales"].sum().reset_index()
left2.plotly_chart(
    px.pie(cat, names="category", values="sales", title="Sales by Category"), use_container_width=True,
)
#Bar Chart
reg = f. groupby("region")["sales"].sum().reset_index().sort_values("sales", ascending=False)
right2.plotly_chart(
    px.bar(reg, x="region", y="sales", title="Sales by Region"),
    use_container_width=True,
)

# Top 10 Countries + Drill down into a category
st , st2 = st.columns(2)
#Ranked Bar Chart
top_countries = (
    f.groupby("country")["sales"].sum().reset_index().sort_values("sales", ascending=False).head(10)
)
fig = px.bar(top_countries, x="sales", y="country", orientation="h", title="Top 10 Countries by Sales")
fig.update_layout(yaxis={"categoryorder": "total ascending"})
st.plotly_chart(fig, use_container_width=True)
#Drill-down Chart
chosen = st2.selectbox("Drill down into a category", sorted(current["category"].unique()))
drill = (
    current[current["category"] == chosen]
    .groupby("sub_category", as_index=False)["profit"]
    .sum()
    .sort_values("profit"))
fig_drill = px.bar(
    drill, x="profit", y="sub_category", orientation="h",
    title=f"Profit by Sub-category - {chosen}",
    color="profit", color_continuous_scale="RdYlGn",
    labels={"profit": "Profit (USD)", "sub_category": ""}, )
st2.plotly_chart(fig_drill, use_container_width=True)

#Data Table
st.divider()
st.subheader("Filtered Data")
st.dataframe(f, use_container_width=True)

st.download_button(
    "Download filtered data (CSV)", f.to_csv(index=False).encode("utf-8"), "filtered_data.csv", "text/csv",
)

# Customer Clusters
st.divider()
st.header("Customer Clusters")

if os.path.exists("customers_clusters.csv"):
    c= pd.read_csv("customers_clusters.csv")

    counts = c["cluster"].value_counts().reset_index()
    counts.columns = ["cluster", "customers"]
    counts["cluster"] = counts["cluster"].astype(str)

    a, b = st.columns(2)
    a.plotly_chart(
        px.pie(counts, names="cluster", values="customers", title="Customers per Cluster"), use_container_width=True,
    )

    profile = c.groupby("cluster")[["Recency", "Frequency", "Total_sales"]].mean().round(1)
    b.subheader("Cluster profiles(averages)")
    b.dataframe(profile)
else:
    st.info("customers_clusters.csv not found yet.")