import streamlit as st
import pandas as pd
from utils.queries import get_monthly_churn_risk

st.set_page_config(layout="wide")
st.title("⚠️ Churn Risk")

segment = st.selectbox("Segment", ["ALL", "Consumer", "Corporate", "SMB"])

@st.cache_data(ttl=300)
def load_data(seg: str) -> pd.DataFrame:
    return get_monthly_churn_risk(seg)

df = load_data(segment)

if df.empty:
    st.info("No churn data available.")
else:
    pivot = df.pivot_table(
        index="MONTH_START_DATE",
        columns="CHURN_RISK_LEVEL",
        values="CUSTOMER_COUNT",
        aggfunc="sum",
        fill_value=0
    )
    st.bar_chart(pivot)
    st.dataframe(df, use_container_width=True)
