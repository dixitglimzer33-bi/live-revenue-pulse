import streamlit as st
import pandas as pd
import requests
import datetime
import plotly.express as px
from streamlit_autorefresh import st_autorefresh

# ------------------ CONFIG ------------------
st.set_page_config(layout="wide")

API_KEY = "b2c64d1697c4b8e0b45e9199790bd73a"

# ------------------ AUTO REFRESH ------------------
refresh_rate = st.slider("Refresh Rate (seconds)", 5, 30, 10)
st_autorefresh(interval=refresh_rate * 1000, key="refresh")

# ------------------ WEATHER FUNCTION ------------------
@st.cache_data(ttl=600)
def get_weather(city):
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}"
        res = requests.get(url).json()
        return res["weather"][0]["main"]
    except:
        return "Clear"

# ------------------ HEADER ------------------
st.title("🟢 Live Revenue Pulse (Advanced)")
st.caption(f"Last updated: {datetime.datetime.now().strftime('%H:%M:%S')}")

# ------------------ LOAD DATA ------------------
df = pd.read_csv("sales_data.csv")

# Fix column spacing issues
df.columns = df.columns.str.strip()

required_cols = {
    "OrderID", "Date", "City", "Product",
    "Quantity", "UnitPrice", "TotalPrice",
    "CustomerType", "PaymentMode"
}

if not required_cols.issubset(df.columns):
    st.error("CSV structure mismatch with advanced generator")
    st.stop()

# ------------------ KPI ------------------
total_revenue = df["TotalPrice"].sum()
total_orders = df["OrderID"].nunique()
avg_order = int(total_revenue / total_orders) if total_orders else 0
top_city = df.groupby("City")["TotalPrice"].sum().idxmax()

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Revenue", f"₹{total_revenue:,}")
c2.metric("Total Orders", total_orders)
c3.metric("Avg Order Value", f"₹{avg_order:,}")
c4.metric("Top City", top_city)

# ------------------ ALERT ------------------
if total_orders > 20:
    st.success("🔥 High Sales Spike")
elif total_orders < 5:
    st.error("🚨 Sales Drop Alert")
else:
    st.info("⚖ Normal Activity")

st.markdown("---")

# ------------------ WEATHER ------------------
cities = df["City"].unique()
city_weather = {city: get_weather(city) for city in cities}

# ------------------ CITY REVENUE ------------------
st.subheader("📊 Revenue by City + Weather")

city_data = df.groupby("City")["TotalPrice"].sum().sort_values(ascending=False)

for city, revenue in city_data.items():
    weather = city_weather.get(city, "Clear")

    tag = "🌧 Rain" if weather == "Rain" else "🔥 Heat" if weather == "Clear" else "☁ Cloud"

    col1, col2 = st.columns([4,1])
    col1.write(f"{city} — ₹{revenue:,}")
    col2.write(tag)

    st.progress(revenue / city_data.max())

st.markdown("---")

# ------------------ CATEGORY ANALYSIS ------------------
st.subheader("📦 Category Performance")

category_data = df.groupby("Category")["TotalPrice"].sum()

fig_cat = px.bar(category_data, title="Revenue by Category")
st.plotly_chart(fig_cat, use_container_width=True)

# ------------------ PAYMENT MODE ------------------
st.subheader("💳 Payment Mode Split")

fig_pay = px.pie(df, names="PaymentMode", values="TotalPrice")
st.plotly_chart(fig_pay, use_container_width=True)

# ------------------ CUSTOMER TYPE ------------------
st.subheader("👥 Customer Type")

cust_data = df.groupby("CustomerType")["TotalPrice"].sum()
st.bar_chart(cust_data)

# ------------------ TREND ------------------
st.subheader("📈 Revenue Trend")

fig = px.line(df, y="TotalPrice", markers=True)
st.plotly_chart(fig, use_container_width=True)

# ------------------ LIVE TABLE ------------------
st.subheader("🔴 Live Sales Feed")

df["Weather"] = df["City"].map(city_weather)

df_display = df.tail(15).sort_values(by="TotalPrice", ascending=False)
st.dataframe(df_display, use_container_width=True)