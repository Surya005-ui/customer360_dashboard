import pandas as pd
from snowflake.snowpark.context import get_active_session

def _get_session():
    return get_active_session()

def run_query(sql: str) -> pd.DataFrame:
    session = _get_session()
    return session.sql(sql).to_pandas()

def build_segment_filter(segment: str) -> str:
    if not segment or segment.upper() == "ALL":
        return ""
    return f" AND segment = '{segment}' "

def build_channel_filter(channel: str) -> str:
    if not channel or channel.upper() == "ALL":
        return ""
    return f" AND channel = '{channel}' "

# -----------------------------
# Engagement
# -----------------------------
def get_monthly_engagement_trends(segment: str = "ALL") -> pd.DataFrame:
    seg_filter = build_segment_filter(segment)
    sql = f"""
    SELECT
        month_start_date,
        segment,
        active_customers,
        avg_engagement,
        avg_recency,
        avg_frequency
    FROM CUSTOMER_360_DB.GOLD.VW_MONTHLY_ENGAGEMENT_TRENDS
    WHERE 1=1
    {seg_filter}
    ORDER BY month_start_date
    """
    return run_query(sql)

# -----------------------------
# Churn
# -----------------------------
def get_monthly_churn_risk(segment: str = "ALL") -> pd.DataFrame:
    seg_filter = build_segment_filter(segment)
    sql = f"""
    SELECT
        month_start_date,
        segment,
        churn_risk_level,
        customer_count,
        avg_churn_risk
    FROM CUSTOMER_360_DB.GOLD.VW_MONTHLY_CHURN_RISK
    WHERE 1=1
    {seg_filter}
    ORDER BY month_start_date
    """
    return run_query(sql)

# -----------------------------
# Channel
# -----------------------------
def get_monthly_channel_behavior(channel: str = "ALL") -> pd.DataFrame:
    ch_filter = build_channel_filter(channel)
    sql = f"""
    SELECT
        month_start_date,
        channel,
        customers,
        total_interactions,
        total_purchases,
        avg_channel_tenure
    FROM CUSTOMER_360_DB.GOLD.VW_MONTHLY_CHANNEL_BEHAVIOR
    WHERE 1=1
    {ch_filter}
    ORDER BY month_start_date
    """
    return run_query(sql)

# -----------------------------
# Support
# -----------------------------
def get_monthly_support_experience(segment: str = "ALL") -> pd.DataFrame:
    seg_filter = build_segment_filter(segment)
    sql = f"""
    SELECT
        month_start_date,
        segment,
        total_tickets,
        avg_satisfaction,
        avg_resolution_hours,
        low_satisfaction_cases
    FROM CUSTOMER_360_DB.GOLD.VW_MONTHLY_SUPPORT_EXPERIENCE
    WHERE 1=1
    {seg_filter}
    ORDER BY month_start_date
    """
    return run_query(sql)
