import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# Data Preprocessing
def preprocess_dataframe(df):
    """
    Cleans and standardizes the dataframe
    Converts Data Object to Datetime
    Converts Valid Object to Boolean
    Normalizes Category to lowercase
    """
    df = df.copy()
    
    df["Date"] = pd.to_datetime(df["Date"],dayfirst=True, format="mixed", errors="coerce")
    df['Valid'] = df['Valid'].map({"Y": True, "N": False})
    df['Category'] = df['Category'].str.strip().str.lower()

    return df

# Analysis functions
def expense_by_category(df, bucket_to_exclude = None):
    """
    Group Everything by Category and see the expenses
    in descending order
    If the set is passed, it will exclude the outliers,
    If it isnt, everything will be included
    """
    
    filtered_df = df

    if bucket_to_exclude is not None : 
        filtered_df = filtered_df[~filtered_df['Category'].isin(bucket_to_exclude)]

    category_expense_df = (
        filtered_df
        .groupby('Category')['Expense']
        .sum()
        .sort_values(ascending = False)
    )

    return category_expense_df

def savings_expense(df, bucket_to_exclude, savings_bucket, total_income):
    """
    My expenses are being compared to my savings
    """
    
    total_expenses = df['Expense'].sum()
    my_expenses = df[~df['Category'].isin(bucket_to_exclude)]['Expense'].sum()
    total_savings = df[df['Category'].isin(savings_bucket)]['Expense'].sum()
    savings_rate = total_savings/total_income

    return total_expenses, my_expenses, total_savings, savings_rate

def savings_breakdown(df, savings_bucket):
    """
    To see the categorical split of my savings
    """
    
    savings_df = (
        df[df['Category'].isin(savings_bucket)]
        .groupby('Category')['Expense']
        .sum()
        .sort_values(ascending = False)
    )

    return savings_df

def viv_spend_for_category(df, var = None):
    """
    To see the valid and invalid spend 
    for any category if its passed
    But it'll be mostly food
    """

    filtered_df = df

    if var is not None:
        filtered_df = filtered_df[filtered_df['Category'] == var]
    
    money_wasted = filtered_df[~filtered_df['Valid']]['Expense'].sum()
    money_spent = filtered_df[filtered_df['Valid']]['Expense'].sum()

    return money_wasted, money_spent

# Plotting functions: 
def plot_expense_by_category(expense_series):
    """
    Bar chart that plots the expenses by category
    Builds from the analysis function above
    Therefore can include or exclude buckets
    """

    expense_series.plot(kind="bar")

    plt.title("Expense by Category")
    # plt.ylabel("Amount Spent")
    plt.xticks(rotation=45)
    # plt.tight_layout()

    # plt.show()

def plot_daily_spend_trend(df, bucket_to_exclude=None, interval=3):
    filtered_df = df
    if bucket_to_exclude is not None:
        filtered_df = filtered_df[~filtered_df['Category'].isin(bucket_to_exclude)]

    daily_spend = (
        filtered_df.groupby('Date')['Expense']
        .sum()
        .sort_index()
    )

    start_date = daily_spend.index.min()
    end_date = daily_spend.index.max()
    num_of_days = (end_date - start_date).days + 1

    fig, ax = plt.subplots(figsize=(10,5))
    ax.plot(daily_spend.index, daily_spend.values, marker="o")

    if num_of_days <= 45:
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=interval))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    elif num_of_days <= 120:
        ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=interval))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    else:
        ax.xaxis.set_major_locator(mdates.MonthLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))

    ax.set_xlim(start_date, end_date)

    ax.set_title("Spending Trend")
    ax.set_xlabel("Date")
    ax.set_ylabel("Amount Spent")

    plt.xticks(rotation=45)
    plt.tight_layout()
    # plt.show()

def plot_expense_distribution(expense_series, bins):
    """
    Histogram which shows the amount of times a certain range of money has been spent 
    """

    expense_series.plot(kind="hist", bins=bins)
    plt.title("Expense Distribution Histogram")    
    plt.xlabel("Amount")
    plt.ylabel("Frequency")
    # plt.tight_layout();
    # plt.show()

def plot_top_N_expenses(df, N):
    """
    Horizontal Bar Chart which displays the top expenses
    """

    sorted_df = df.sort_values("Expense", ascending=False).head(N)

    sorted_df["Label"] = sorted_df["Category"].str.title() + " | " + sorted_df["Description"]
    sorted_df.plot(kind="barh", x="Label", y="Expense", legend=False)

    plt.title(f"Top {N} Expenses : ")
    # plt.xlabel("Amount")
    plt.ylabel("")

    # plt.show()

def generate_monthly_report_data(
    df,
    exclude_bucket,
    savings_bucket,
    total_income,
    top_n=5,
    focus_category="food"
):
    """
    Central orchestration function.
    Returns all metrics and datasets needed for the report UI.
    """

    report = {}

    report["expense_by_category"] = expense_by_category(
        df,
        bucket_to_exclude=exclude_bucket
    )

    total_expenses, my_expenses, total_savings, savings_rate = savings_expense(
        df,
        bucket_to_exclude=exclude_bucket,
        savings_bucket=savings_bucket,
        total_income=total_income
    )

    report["total_expenses"] = total_expenses
    report["my_expenses"] = my_expenses
    report["total_savings"] = total_savings
    report["savings_rate"] = savings_rate

    report["savings_breakdown"] = savings_breakdown(
        df,
        savings_bucket
    )

    invalid_spend, valid_spend = viv_spend_for_category(
        df,
        var=focus_category
    )

    report["invalid_spend"] = invalid_spend
    report["valid_spend"] = valid_spend

    report["top_expenses_df"] = (
        df.sort_values("Expense", ascending=False)
        .head(top_n)
    )

    daily_spend = (
        df[~df["Category"].isin(exclude_bucket)]
        .groupby("Date")["Expense"]
        .sum()
        .sort_index()
    )

    report["daily_spend"] = daily_spend

    return report
