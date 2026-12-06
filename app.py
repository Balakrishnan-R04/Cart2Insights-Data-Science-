from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

BASE=Path(__file__).resolve().parent
P=BASE/"data"/"processed"
st.set_page_config(page_title="Cart2Insights India",page_icon="📊",layout="wide")
st.title("📊 Cart2Insights | Tamil Nadu E-Commerce Analytics")
st.caption("Demonstration dataset containing synthetic Tamil Nadu e-commerce records.")

def read(name):
    path=P/name
    return pd.read_csv(path,parse_dates=["order_date","actual_delivery_date","estimated_delivery_date"],low_memory=False)

order_path=P/"order_analysis.csv"
item_path=P/"item_analysis.csv"
if not order_path.exists() or not item_path.exists():
    st.warning("Run `python run_pipeline.py` first.")
    st.stop()
orders=read("order_analysis.csv")
items=pd.read_csv(item_path,low_memory=False)

st.sidebar.header("Filters")
cities=sorted(orders["ship_city"].dropna().unique().tolist())
selected=st.sidebar.multiselect("City",cities,default=cities)
statuses=sorted(orders["order_status"].dropna().unique().tolist())
selected_status=st.sidebar.multiselect("Order status",statuses,default=statuses)
d=orders[orders["ship_city"].isin(selected)&orders["order_status"].isin(selected_status)].copy()
if d.empty:
    st.info("No records for selected filters.")
    st.stop()

revenue=d["order_value"].sum()
aov=d["order_value"].mean()
k1,k2,k3,k4=st.columns(4)
k1.metric("Order value (₹)",f"₹{revenue:,.0f}")
k2.metric("Orders",f"{d.order_id.nunique():,}")
k3.metric("Customers",f"{d.customer_id.nunique():,}")
k4.metric("Average order value",f"₹{aov:,.0f}")

left,right=st.columns(2)
monthly=d.dropna(subset=["order_date"]).assign(month=lambda x:x["order_date"].dt.to_period("M").astype(str)).groupby("month",as_index=False)["order_value"].sum()
left.plotly_chart(px.line(monthly,x="month",y="order_value",markers=True,title="Monthly order value"),use_container_width=True)
city=d.groupby("ship_city",as_index=False)["order_value"].sum().sort_values("order_value",ascending=False)
right.plotly_chart(px.bar(city,x="ship_city",y="order_value",title="Order value by Tamil Nadu city"),use_container_width=True)

left,right=st.columns(2)
pay=d["payment_method"].value_counts().rename_axis("payment_method").reset_index(name="orders")
left.plotly_chart(px.pie(pay,names="payment_method",values="orders",title="Payment method mix"),use_container_width=True)
cat=items.groupby("category",as_index=False)["item_total"].sum().sort_values("item_total",ascending=False)
right.plotly_chart(px.bar(cat,x="category",y="item_total",title="Value by product category"),use_container_width=True)

left,right=st.columns(2)
delivery=d["delivery_status"].value_counts().rename_axis("delivery_status").reset_index(name="orders")
left.plotly_chart(px.bar(delivery,x="delivery_status",y="orders",title="On-time vs delayed delivered orders"),use_container_width=True)
rating=d.dropna(subset=["review_score"]).groupby("delivery_status",as_index=False)["review_score"].mean()
right.plotly_chart(px.bar(rating,x="delivery_status",y="review_score",title="Average review score by delivery status"),use_container_width=True)

st.subheader("Top sellers")
seller=items.groupby("seller_id",as_index=False)["item_total"].sum().nlargest(10,"item_total")
st.plotly_chart(px.bar(seller,x="seller_id",y="item_total",title="Top 10 sellers by item value"),use_container_width=True)
st.subheader("Filtered order data")
st.dataframe(d.head(500),use_container_width=True)
st.download_button("Download filtered orders",d.to_csv(index=False).encode(), "filtered_orders.csv","text/csv")
