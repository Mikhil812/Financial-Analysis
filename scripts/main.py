import pandas as pd
from analysis import *

FILE_PATH = "data/Finance Tracker - October_25.csv"

EXCLUDE_BUCKET = {"rd", "sip", "trading"}
SAVINGS_BUCKET = {"rd", "sip"}
TOTAL_INCOME = 15000

def main():

    df = pd.read_csv(FILE_PATH)
    df = preprocess_dataframe(df)

    report = generate_monthly_report_data(
        df,
        exclude_bucket=EXCLUDE_BUCKET,
        savings_bucket=SAVINGS_BUCKET,
        total_income=TOTAL_INCOME,
        top_n=5,
        focus_category="food"
    )

    # --- QUICK CONSOLE SUMMARY ---
    print("\n===== MONTHLY FINANCIAL SUMMARY =====\n")
    print("Total Expenses:", report["total_expenses"])
    print("Core Expenses:", report["core_expenses"])
    print("Total Savings:", report["total_savings"])
    print("Savings Rate:", round(report["savings_rate"] * 100, 2), "%")

    print("\nExpense By Category:")
    print(report["expense_by_category"])

    print("\nSavings Breakdown:")
    print(report["savings_breakdown"])

    print("\nFood Invalid Spend:", report["invalid_spend"])
    print("Food Valid Spend:", report["valid_spend"])

    # --- PLOTS ---
    plot_expense_by_category(report["expense_by_category"])
    plot_top_N_expenses(df, 5)
    plot_daily_spend_trend(df, bucket_to_exclude=EXCLUDE_BUCKET)
    plot_expense_distribution(df['Expense'], 10)

if __name__ == "__main__":
    main()
