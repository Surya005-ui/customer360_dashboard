import streamlit as st
import pandas as pd
from utils.queries import get_monthly_engagement_trends

st.set_page_config(layout="wide")
st.title("📈 Engagement Trends")

segment = st.selectbox("Segment", ["ALL", "Consumer", "Corporate", "SMB"])

@st.cache_data(ttl=300)
def load_data(seg: str) -> pd.DataFrame:
    return get_monthly_engagement_trends(seg)

df = load_data(segment)

if df.empty:
    st.info("No engagement data available.")
else:
    pivot = df.pivot(
        index="MONTH_START_DATE",
        columns="SEGMENT",
        values="AVG_ENGAGEMENT"
    )
    st.line_chart(pivot)
    st.dataframe(df, use_container_width=True)
