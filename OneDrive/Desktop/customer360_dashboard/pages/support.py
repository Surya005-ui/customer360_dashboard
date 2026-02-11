import streamlit as st
import pandas as pd
from utils.queries import get_monthly_support_experience

st.set_page_config(layout="wide")
st.title("🛠️ Support Experience")

segment = st.selectbox("Segment", ["ALL", "Consumer", "Corporate", "SMB"])

@st.cache_data(ttl=300)
def load_data(seg: str) -> pd.DataFrame:
    return get_monthly_support_experience(seg)

df = load_data(segment)

if df.empty:
    st.info("No support data available.")
else:
    pivot = df.pivot_table(
        index="MONTH_START_DATE",
        columns="SEGMENT",
        values="TOTAL_TICKETS",
        aggfunc="sum",
        fill_value=0
    )
    st.line_chart(pivot)
    st.dataframe(df, use_container_width=True)
