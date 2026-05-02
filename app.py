# To start : streamlit run app.py

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from scripts.analysis import (
    preprocess_dataframe,
    generate_monthly_report_data,
    plot_expense_by_category,
    plot_daily_spend_trend,
    plot_expense_distribution,
    plot_top_N_expenses
)

st.set_page_config(page_title="Finance Dashboard", layout="wide")
st.markdown("""
<style>
div[data-testid="stPyplot"] {
    height: 360px;
}
</style>
""", unsafe_allow_html=True)

st.title("📊 Personal Finance Analytics Dashboard")

uploaded_file = st.file_uploader("Upload your finance CSV", type=['csv'])
if uploaded_file is None:
    st.stop()

st.sidebar.header("Configuration")

@st.cache_data
def load_and_preprocess(file):
    df = pd.read_csv(file)
    return preprocess_dataframe(df)

df = load_and_preprocess(uploaded_file)
st.success("File Loaded Successfully !")

# df_display = df.copy()
# df_display["Date"] = df_display["Date"].dt.strftime("%d-%m-%Y")
# st.write("Preview:")
# st.dataframe(df_display.head())

# Sidebar inputs
total_income = st.sidebar.number_input(
    "Total Monthly Income",
    min_value=0,
    value=60000,
    step=1000
)

categories = sorted(df['Category'].dropna().unique())
default_values = [x for x in ["rd", "sip", "ef", "savings", "compulsory"] if x in categories]
exclude_bucket = st.sidebar.multiselect(
    "Exclude Bucket",
    options = categories,
    default=default_values
)
savings_bucket = st.sidebar.multiselect(
    "Savings Bucket",
    options=categories,
    default=default_values
)

focus_category = st.sidebar.selectbox(
    "Focus Category for Valid vs Invalid Spend",
    options=categories,
    index=categories.index("food") if "food" in categories else 0
)

top_n = st.sidebar.slider(
    "Number of top expenses to show",
    min_value=3,
    max_value=10,
    value=5
)

# Generate report and connect UI -> Analytics
report = generate_monthly_report_data(
    df=df,
    exclude_bucket=exclude_bucket,
    savings_bucket=savings_bucket,
    total_income=total_income,
    top_n=top_n,
    focus_category=focus_category
)

st.subheader("🏦 Monthly Overview")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Expenses", f"₹ {report['total_expenses']:,.0f}")
col2.metric("My Expenses", f"₹ {report['my_expenses']:,.0f}")
col3.metric("Total Savings", f"₹ {report['total_savings']:,.0f}")
col4.metric("Savings Rate", f"{report['savings_rate']*100:.2f}%")

st.subheader("🍕 Focus Category ")
col1, col2, col3 = st.columns(3)
col1.metric("Total Spend", f"₹ {report['valid_spend'] + report['invalid_spend']:,.0f}")
col2.metric("Valid Spend", f"₹ {report['valid_spend']:,.0f}")
col3.metric("Invalid Spend", f"₹ {report['invalid_spend']:,.0f}")

st.subheader("Savings Breakdown")
st.dataframe(report['savings_breakdown'])

col1, col2 = st.columns(2)
with col1 : 
    st.subheader("〰 Expense by Category")
    plot_expense_by_category(report["expense_by_category"])
    st.pyplot(plt.gcf(), width="stretch")
    plt.close("all")

with col2 :
    st.subheader("📶 Money Distribution")
    fig = plot_expense_distribution(df['Expense'], 10)
    st.pyplot(plt.gcf(), width="stretch")
    plt.close("all")

col3, col4 = st.columns(2)
with col3 : 
    st.subheader("🤑 Top Expenses")
    plot_top_N_expenses(report["top_expenses_df"], N=top_n)
    st.pyplot(plt.gcf(), width="stretch")
    plt.close("all")

with col4 : 
    st.subheader("📈 Daily Spending Trend")
    plot_daily_spend_trend(df, bucket_to_exclude=exclude_bucket)
    st.pyplot(plt.gcf(), width="stretch")
    plt.close("all")