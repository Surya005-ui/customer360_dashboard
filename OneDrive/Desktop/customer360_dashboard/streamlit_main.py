import streamlit as st
import pandas as pd
from snowflake.snowpark.context import get_active_session
import re

st.set_page_config(page_title="Customer 360 Dashboard", layout="wide")
st.title("📊 Customer 360 Dashboard")

session = get_active_session()

@st.cache_data(ttl=300)
def run_query(query: str) -> pd.DataFrame:
    return session.sql(query).to_pandas()

# -------------------------
# Sidebar Filters
# -------------------------
st.sidebar.header("Filters")

segment = st.sidebar.selectbox("Segment", ["ALL", "Consumer", "Corporate", "SMB"])
channel = st.sidebar.selectbox("Channel", ["ALL", "Web", "Mobile", "Email"])

segment_filter = "" if segment == "ALL" else f" AND segment = '{segment}'"
channel_filter = "" if channel == "ALL" else f" AND channel = '{channel}'"

# -------------------------
# KPI Section (Latest Month)
# -------------------------
kpi_query = f"""
WITH latest_month AS (
    SELECT MAX(month_start_date) AS m
    FROM CUSTOMER_360_DB.GOLD.VW_MONTHLY_ENGAGEMENT_TRENDS
)
SELECT
    SUM(active_customers) AS active_customers,
    ROUND(AVG(avg_engagement), 2) AS avg_engagement,
    ROUND(AVG(avg_recency), 2) AS avg_recency,
    ROUND(AVG(avg_frequency), 2) AS avg_frequency
FROM CUSTOMER_360_DB.GOLD.VW_MONTHLY_ENGAGEMENT_TRENDS
WHERE month_start_date = (SELECT m FROM latest_month)
{segment_filter}
"""

kpi_df = run_query(kpi_query)

if not kpi_df.empty:
    row = kpi_df.iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Active Customers", int(row["ACTIVE_CUSTOMERS"] or 0))
    c2.metric("Avg Engagement", float(row["AVG_ENGAGEMENT"] or 0))
    c3.metric("Avg Recency", float(row["AVG_RECENCY"] or 0))
    c4.metric("Avg Frequency", float(row["AVG_FREQUENCY"] or 0))

st.divider()

# -------------------------
# Engagement Trends
# -------------------------
st.subheader("📈 Engagement Trends")

eng_query = f"""
SELECT
    month_start_date,
    segment,
    active_customers,
    avg_engagement
FROM CUSTOMER_360_DB.GOLD.VW_MONTHLY_ENGAGEMENT_TRENDS
WHERE 1=1
{segment_filter}
ORDER BY month_start_date
"""

eng_df = run_query(eng_query)

if not eng_df.empty:
    pivot_eng = eng_df.pivot(index="MONTH_START_DATE", columns="SEGMENT", values="AVG_ENGAGEMENT")
    st.line_chart(pivot_eng)

st.divider()

# -------------------------
# Churn Risk
# -------------------------
st.subheader("⚠️ Churn Risk Distribution")

churn_query = f"""
SELECT
    month_start_date,
    churn_risk_level,
    customer_count
FROM CUSTOMER_360_DB.GOLD.VW_MONTHLY_CHURN_RISK
WHERE 1=1
{segment_filter}
ORDER BY month_start_date
"""

churn_df = run_query(churn_query)

if not churn_df.empty:
    pivot_churn = churn_df.pivot_table(
        index="MONTH_START_DATE",
        columns="CHURN_RISK_LEVEL",
        values="CUSTOMER_COUNT",
        aggfunc="sum",
        fill_value=0
    )
    st.bar_chart(pivot_churn)

st.divider()

# -------------------------
# Channel Behavior
# -------------------------
st.subheader("📱 Channel Behavior")

channel_query = f"""
SELECT
    month_start_date,
    channel,
    total_interactions
FROM CUSTOMER_360_DB.GOLD.VW_MONTHLY_CHANNEL_BEHAVIOR
WHERE 1=1
{channel_filter}
ORDER BY month_start_date
"""

channel_df = run_query(channel_query)

if not channel_df.empty:
    pivot_channel = channel_df.pivot_table(
        index="MONTH_START_DATE",
        columns="CHANNEL",
        values="TOTAL_INTERACTIONS",
        aggfunc="sum",
        fill_value=0
    )
    st.line_chart(pivot_channel)

st.divider()

# -------------------------
# Support Experience
# -------------------------
st.subheader("🛠️ Support Experience")

support_query = f"""
SELECT
    month_start_date,
    segment,
    total_tickets
FROM CUSTOMER_360_DB.GOLD.VW_MONTHLY_SUPPORT_EXPERIENCE
WHERE 1=1
{segment_filter}
ORDER BY month_start_date
"""

support_df = run_query(support_query)

if not support_df.empty:
    pivot_support = support_df.pivot_table(
        index="MONTH_START_DATE",
        columns="SEGMENT",
        values="TOTAL_TICKETS",
        aggfunc="sum",
        fill_value=0
    )
    st.line_chart(pivot_support)

st.divider()

# -------------------------
# Customer Drilldown
# -------------------------
st.subheader("🔎 Customer Drilldown")

customer_id = st.text_input("Enter CUSTOMER_ID (e.g., CUST0001)").strip().upper()

if customer_id:
    if not re.match(r"^CUST\d{4}$", customer_id):
        st.error("Invalid CUSTOMER_ID format (expected like CUST0001).")
    else:
        profile_query = f"""
        SELECT *
        FROM CUSTOMER_360_DB.GOLD.CUSTOMER_360_PROFILE
        WHERE CUSTOMER_ID = '{customer_id}'
        """
        profile_df = run_query(profile_query)

        if profile_df.empty:
            st.warning("No customer found.")
        else:
            st.dataframe(profile_df, use_container_width=True)
