import streamlit as st
import sqlite3
import pandas as pd

DB_PATH = 'fleet.db'

st.set_page_config(page_title="Fleet Checklist Dashboard", layout="wide")
st.title("🚛 Fleet Checklist Dashboard")

@st.cache
def load_data():
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query("SELECT * FROM checklists ORDER BY id DESC", conn)
    return df

def filter_data(df, week, driver):
    if week != "All":
        df = df[df['week'] == week]
    if driver != "All":
        df = df[df['driver'] == driver]
    return df

# Load data
df = load_data()

if df.empty:
    st.warning("No checklist data found in the database.")
    st.stop()

# Sidebar filters
with st.sidebar:
    st.header("🔍 Filter Options")
    week_options = ["All"] + sorted(df['week'].dropna().unique().tolist())
    driver_options = ["All"] + sorted(df['driver'].dropna().unique().tolist())
    selected_week = st.selectbox("Week Commencing", week_options)
    selected_driver = st.selectbox("Driver Name", driver_options)

# Apply filters
filtered_df = filter_data(df, selected_week, selected_driver)

# Show results
st.metric("Total Records", len(filtered_df))
st.dataframe(filtered_df)
