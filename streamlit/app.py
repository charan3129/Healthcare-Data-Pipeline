"""
Healthcare Analytics Dashboard.
Connects to Snowflake Gold layer: top drugs by state, drug spending trends,
adverse event heatmap, provider prescribing patterns.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import snowflake.connector
from config import SNOWFLAKE_CONFIG

st.set_page_config(page_title="Healthcare Analytics", layout="wide")

@st.cache_resource
def get_conn():
    try:
        return snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    except Exception as e:
        st.error(f"Connection failed: {e}")
        return None

@st.cache_data(ttl=300)
def query(sql):
    conn = get_conn()
    if not conn:
        return pd.DataFrame()
    try:
        cur = conn.cursor()
        cur.execute(sql)
        return pd.DataFrame(cur.fetchall(), columns=[d[0] for d in cur.description])
    except Exception as e:
        st.error(f"Query failed: {e}")
        return pd.DataFrame()

# Sidebar
st.sidebar.title("Filters")
states_df = query("SELECT DISTINCT state FROM ANALYTICS.DIM_PROVIDERS ORDER BY state")
states = states_df["STATE"].tolist() if not states_df.empty else []
sel_states = st.sidebar.multiselect("State", states, default=states[:10] if len(states) > 10 else states)
sf = f"AND p.state IN ({','.join(repr(s) for s in sel_states)})" if sel_states else ""

# Header
st.title("Healthcare Analytics Dashboard")
st.markdown("Medicare prescribing patterns, drug spending trends, and adverse event analysis")

# KPIs
kpi = query(f"""SELECT COUNT(DISTINCT f.provider_key) AS providers,
    COUNT(DISTINCT f.drug_key) AS drugs,
    SUM(f.total_claim_count) AS total_claims,
    SUM(f.total_drug_cost) AS total_cost
FROM ANALYTICS.FACT_PRESCRIPTIONS f
JOIN ANALYTICS.DIM_PROVIDERS p ON f.provider_key = p.provider_key
WHERE 1=1 {sf}""")
if not kpi.empty:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Providers", f"{kpi['PROVIDERS'].iloc[0]:,.0f}")
    c2.metric("Unique Drugs", f"{kpi['DRUGS'].iloc[0]:,.0f}")
    c3.metric("Total Claims", f"{kpi['TOTAL_CLAIMS'].iloc[0]:,.0f}")
    c4.metric("Total Drug Cost", f"${kpi['TOTAL_COST'].iloc[0]:,.0f}")

# Top Drugs
l, r = st.columns(2)
with l:
    st.subheader("Top Prescribed Drugs by Cost")
    drugs = query(f"""SELECT d.generic_name, SUM(f.total_drug_cost) AS cost, SUM(f.total_claim_count) AS claims
    FROM ANALYTICS.FACT_PRESCRIPTIONS f
    JOIN ANALYTICS.DIM_DRUGS d ON f.drug_key = d.drug_key
    JOIN ANALYTICS.DIM_PROVIDERS p ON f.provider_key = p.provider_key
    WHERE 1=1 {sf} GROUP BY d.generic_name ORDER BY cost DESC LIMIT 15""")
    if not drugs.empty:
        st.plotly_chart(px.bar(drugs, x="COST", y="GENERIC_NAME", orientation="h",
            color="CLAIMS", height=450, template="plotly_white"
        ).update_layout(yaxis=dict(autorange="reversed")), use_container_width=True)

with r:
    st.subheader("Adverse Events by Drug")
    ae = query("SELECT drug_name, total_adverse_events, serious_events FROM ANALYTICS.AGG_DRUG_SAFETY ORDER BY total_adverse_events DESC LIMIT 15")
    if not ae.empty:
        st.plotly_chart(px.bar(ae, x="DRUG_NAME", y=["TOTAL_ADVERSE_EVENTS", "SERIOUS_EVENTS"],
            barmode="group", height=450, template="plotly_white"
        ).update_layout(xaxis_tickangle=-45), use_container_width=True)

# Specialty breakdown
st.subheader("Prescribing by Specialty")
spec = query(f"""SELECT p.specialty, COUNT(DISTINCT p.npi) AS providers,
    SUM(f.total_drug_cost) AS cost, SUM(f.total_claim_count) AS claims
FROM ANALYTICS.FACT_PRESCRIPTIONS f
JOIN ANALYTICS.DIM_PROVIDERS p ON f.provider_key = p.provider_key
WHERE 1=1 {sf} GROUP BY p.specialty ORDER BY cost DESC LIMIT 20""")
if not spec.empty:
    st.plotly_chart(px.treemap(spec, path=["SPECIALTY"], values="COST",
        color="CLAIMS", height=400, template="plotly_white"), use_container_width=True)

st.markdown("---")
st.markdown("*Data sourced from CMS Medicare APIs and openFDA. Dashboard auto-refreshes every 5 minutes.*")
