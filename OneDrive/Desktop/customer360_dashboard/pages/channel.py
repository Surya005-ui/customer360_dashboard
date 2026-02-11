import streamlit as st
import pandas as pd
from utils.queries import get_monthly_channel_behavior

st.set_page_config(layout="wide")
st.title("📱 Channel Behavior")

channel = st.selectbox("Channel", ["ALL", "Web", "Mobile", "Email"])

@st.cache_data(ttl=300)
def load_data(ch: str) -> pd.DataFrame:
    return get_monthly_channel_behavior(ch)

df = load_data(channel)

if df.empty:
    st.info("No channel data available.")
else:
    pivot = df.pivot_table(
        index="MONTH_START_DATE",
        columns="CHANNEL",
        values="TOTAL_INTERACTIONS",
        aggfunc="sum",
        fill_value=0
    )
    st.line_chart(pivot)
    st.dataframe(df, use_container_width=True)
