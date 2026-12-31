# Streamlit Dashboard - Sales Dashboard

import streamlit as st
import pandas as pd
import plotly.express as px

# Define dahsboard configuration and layout 
st.set_page_config(page_title=f"Sales Dashboard", layout="wide")

# use cache data
@st.cache_data
def load_data():
    #url = "https://raw.githubusercontent.com/yannie28/Global-Superstore/master/Global_Superstore(CSV).csv"

    url="https://powerbidocs.com/wp-content/uploads/2019/11/Global-Superstore.csv"
    df = pd.read_csv(url, encoding="latin1")
    return df

df = load_data()

# Convert "Order Date" to datetime (YYYY-MM-DD) format, specify it explicitly
df["Order Date"] = pd.to_datetime(df["Order Date"], monthfirst=True,  errors="coerce")
df = df.dropna(subset=["Order Date"])

# Extract Year from "Order Date"
df["Year"] = df["Order Date"].dt.year.astype(str)

# Extract Year from "Order Date" for filtering in the sidebar
st.sidebar.header("Filters")
year = st.sidebar.selectbox("Select Year", sorted(df["Year"].unique()))
region = st.sidebar.multiselect("Select Region", df["Region"].unique(), default=df["Region"].unique())

# filter the data
filtered_df = df[(df["Year"] == year) & (df["Region"].isin(region))]

# Calculate key metrics for the filtered data
total_sales = int(filtered_df["Sales"].sum())
total_profit = int(filtered_df["Profit"].sum())
total_customers = filtered_df["Customer ID"].nunique()

# Display the dashboard title with the selected year
st.title(f"Sales Dashboard — {year}")

# Display Key Performance Indicators (KPIs)
kpi1, kpi2, kpi3 = st.columns(3)
kpi1.metric("Total Sales", f"${total_sales:,.2f}")
kpi1.metric("Total Profit", f"${total_profit:,.2f}")
kpi1.metric("Total Customer", f"{total_customers:,}")

# Add Markdown
st.markdown("---------------------------------------------")

# Display Sales Trend and Top Products
col1, col2 = st.columns([2, 1]) 
with col1:
    sales_trend = filtered_df.groupby(filtered_df["Order Date"].dt.to_period("M"))["Sales"].sum().reset_index()
    sales_trend["Order Date"] = sales_trend["Order Date"].dt.to_timestamp()
    fig = px.line(sales_trend, x="Order Date", y="Sales", title="Monthly Sales Trend")
    st.plotly_chart(fig, use_container_width=True)

# Same patten for col2
with col2:
    top_products = filtered_df.groupby("Product Name")["Sales"].sum().nlargest(5).reset_index()
    fig = px.bar(top_products, x="Sales", y="Product Name", orientation="h", 
                 title="Top 5 Products by Sales").update_yaxes(categoryorder="total ascending")
    st.plotly_chart(fig, use_container_width=True)
