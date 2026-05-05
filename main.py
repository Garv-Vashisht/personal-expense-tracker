import pandas as pd
import numpy as np
import sqlite3
import os
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import random

# =========================
# 1. CREATE FOLDERS
# =========================
os.makedirs("data", exist_ok=True)
os.makedirs("db", exist_ok=True)
os.makedirs("outputs/images", exist_ok=True)
os.makedirs("outputs/reports", exist_ok=True)

DB_PATH = "db/expenses.db"

# =========================
# 2. DATABASE SETUP
# =========================
def init_db():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        category TEXT,
        amount REAL,
        payment_method TEXT,
        description TEXT
    )
    """)
    con.commit()
    con.close()

# =========================
# 3. SYNTHETIC DATA GENERATION
# =========================
def generate_data(n=500):
    categories = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health"]
    payment_methods = ["UPI", "Card", "Cash"]

    data = []
    start_date = datetime(2025, 1, 1)

    for _ in range(n):
        date = start_date + timedelta(days=random.randint(0, 300))
        category = random.choice(categories)
        amount = round(random.uniform(50, 2000), 2)
        payment = random.choice(payment_methods)
        desc = f"{category} expense"

        data.append([date.strftime("%Y-%m-%d"), category, amount, payment, desc])

    df = pd.DataFrame(data, columns=["date", "category", "amount", "payment_method", "description"])
    df.to_csv("data/expenses.csv", index=False)
    return df

# =========================
# 4. LOAD DATA INTO SQLITE
# =========================
def load_to_db(df):
    con = sqlite3.connect(DB_PATH)
    df.to_sql("expenses", con, if_exists="replace", index=False)
    con.close()

# =========================
# 5. LOAD FROM DB
# =========================
def fetch_data():
    con = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM expenses", con)
    con.close()
    return df

# =========================
# 6. ANALYSIS
# =========================
def analyze(df):
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M")

    # KPIs
    total_spent = df["amount"].sum()
    avg_daily = df.groupby(df["date"].dt.date)["amount"].sum().mean()

    category_sum = df.groupby("category")["amount"].sum().sort_values(ascending=False)
    monthly_sum = df.groupby("month")["amount"].sum()

    payment_sum = df.groupby("payment_method")["amount"].sum()

    print("\n===== FINANCIAL SUMMARY =====")
    print("Total Spending:", total_spent)
    print("Average Daily Spending:", avg_daily)

    return category_sum, monthly_sum, payment_sum, df

# =========================
# 7. VISUALIZATION + SAVE IMAGES
# =========================
def create_plots(category_sum, monthly_sum, payment_sum, df):

    # 1. Category wise
    plt.figure(figsize=(8,5))
    category_sum.plot(kind="bar", color="skyblue")
    plt.title("Category Wise Spending")
    plt.ylabel("Amount")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("outputs/images/category_wise_expense.png")
    plt.close()

    # 2. Monthly trend
    plt.figure(figsize=(8,5))
    monthly_sum.plot(marker="o", color="green")
    plt.title("Monthly Spending Trend")
    plt.ylabel("Amount")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("outputs/images/monthly_spending_trend.png")
    plt.close()

    # 3. Payment method
    plt.figure(figsize=(6,6))
    payment_sum.plot(kind="pie", autopct="%1.1f%%")
    plt.title("Payment Method Distribution")
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig("outputs/images/payment_method_distribution.png")
    plt.close()

    # 4. Daily trend
    daily = df.groupby("date")["amount"].sum()
    plt.figure(figsize=(10,5))
    daily.plot(color="red")
    plt.title("Daily Spending Trend")
    plt.ylabel("Amount")
    plt.tight_layout()
    plt.savefig("outputs/images/daily_spending_trend.png")
    plt.close()

# =========================
# 8. REPORT GENERATION
# =========================
def generate_report(df):
    report_path = "outputs/reports/monthly_report.csv"
    df.to_csv(report_path, index=False)
    print("\nReport saved at:", report_path)

# =========================
# 9. MAIN EXECUTION
# =========================
def main():

    print("\n🚀 Starting Expense Tracker System...\n")

    init_db()

    print("📊 Generating synthetic data...")
    df = generate_data()

    print("💾 Loading into database...")
    load_to_db(df)

    print("📥 Fetching from database...")
    df = fetch_data()

    print("📊 Running analysis...")
    category_sum, monthly_sum, payment_sum, df = analyze(df)

    print("📈 Creating visualizations...")
    create_plots(category_sum, monthly_sum, payment_sum, df)

    print("📄 Generating report...")
    generate_report(df)

    print("\n✅ PROJECT COMPLETED SUCCESSFULLY!")
    print("📁 Check outputs/images and outputs/reports")

if __name__ == "__main__":
    main()