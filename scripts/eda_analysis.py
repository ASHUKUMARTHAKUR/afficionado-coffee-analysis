import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

DATA_PATH = os.path.join("data", "processed", "cleaned_coffee_sales.csv")
CHART_DIR = os.path.join("outputs", "charts")
os.makedirs(CHART_DIR, exist_ok=True)

plt.style.use("seaborn-v0_8-whitegrid")
PALETTE = ["#2E4057", "#D1495B", "#00798C", "#EDAE49", "#66A182"]


def main():
    df = pd.read_csv(DATA_PATH, parse_dates=["transaction_date"])
    dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    bucket_order = ["Morning (6-11)", "Afternoon (12-16)", "Evening (17-21)", "Late hours (22-5)"]

    # ==========================================================
    # 1. SALES TREND ANALYSIS (Daily, Weekly & Store-Level)
    # ==========================================================
    daily = (
        df.groupby("transaction_date")
        .agg(Revenue=("revenue", "sum"), Transactions=("transaction_id", "count"), Quantity=("transaction_qty", "sum"))
        .reset_index()
    )
    daily["Rolling_7D_Rev"] = daily["Revenue"].rolling(7, min_periods=1).mean()

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(daily["transaction_date"], daily["Revenue"], color="#A0AEC0", alpha=0.55, linewidth=1.2, label="Daily Revenue")
    ax.plot(daily["transaction_date"], daily["Rolling_7D_Rev"], color="#2E4057", linewidth=2.5, label="7-Day Moving Average")
    ax.set_title("Daily Revenue Trend with 7-Day Moving Average (Jan - Jun 2025)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Revenue ($)")
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "01_daily_revenue_trend.png"), dpi=300)
    plt.close()

    # Monthly / Store-level trend comparison
    df["year_month"] = df["transaction_date"].dt.to_period("M").astype(str)
    monthly_store = df.groupby(["year_month", "store_location"])["revenue"].sum().unstack()

    fig, ax = plt.subplots(figsize=(10, 5))
    for idx, store in enumerate(monthly_store.columns):
        ax.plot(monthly_store.index, monthly_store[store], marker="o", linewidth=2.3, color=PALETTE[idx], label=store)
    ax.set_title("Monthly Revenue Growth Across Store Locations (2025)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Month")
    ax.set_ylabel("Monthly Revenue ($)")
    ax.legend(title="Store Location")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "02_monthly_store_trend.png"), dpi=300)
    plt.close()

    print("\n=== 1. MONTHLY REVENUE SUMMARY ===")
    print(df.groupby("year_month").agg(Transactions=("transaction_id", "count"), Quantity=("transaction_qty", "sum"), Revenue=("revenue", "sum")).round(2))

    # ==========================================================
    # 2. DAY-OF-WEEK PERFORMANCE & WEEKDAY VS WEEKEND
    # ==========================================================
    daily_dow = (
        df.groupby(["transaction_date", "day_of_week", "day_type"])
        .agg(daily_rev=("revenue", "sum"), daily_txns=("transaction_id", "count"))
        .reset_index()
    )
    dow_summary = (
        daily_dow.groupby("day_of_week")
        .agg(Avg_Daily_Revenue=("daily_rev", "mean"), Avg_Daily_Txns=("daily_txns", "mean"), Total_Revenue=("daily_rev", "sum"))
        .reindex(dow_order)
        .round(2)
    )

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    axes[0].bar(dow_summary.index, dow_summary["Avg_Daily_Revenue"], color="#00798C")
    axes[0].set_title("Average Daily Revenue by Day of Week", fontsize=12, fontweight="bold")
    axes[0].set_ylabel("Avg Revenue ($ / Day)")
    axes[0].tick_params(axis="x", rotation=30)

    axes[1].bar(dow_summary.index, dow_summary["Avg_Daily_Txns"], color="#EDAE49")
    axes[1].set_title("Average Daily Transactions by Day of Week", fontsize=12, fontweight="bold")
    axes[1].set_ylabel("Avg Transactions / Day")
    axes[1].tick_params(axis="x", rotation=30)

    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "03_day_of_week_performance.png"), dpi=300)
    plt.close()

    print("\n=== 2. DAY-OF-WEEK & WEEKDAY VS WEEKEND SUMMARY ===")
    print(dow_summary)
    print("\nWeekday vs Weekend Average per Day:")
    print(daily_dow.groupby("day_type")[["daily_rev", "daily_txns"]].mean().round(2))

    # ==========================================================
    # 3. TIME-OF-DAY DEMAND ANALYSIS
    # ==========================================================
    hourly = (
        df.groupby("hour")
        .agg(Transactions=("transaction_id", "count"), Revenue=("revenue", "sum"), Quantity=("transaction_qty", "sum"))
        .reset_index()
    )

    fig, ax1 = plt.subplots(figsize=(11, 5))
    ax1.bar(hourly["hour"], hourly["Transactions"], color="#2E4057", alpha=0.8, label="Transactions")
    ax1.set_xlabel("Hour of Day (0 - 23)")
    ax1.set_ylabel("Transaction Count", color="#2E4057")
    ax1.set_xticks(range(6, 21))

    ax2 = ax1.twinx()
    ax2.plot(hourly["hour"], hourly["Revenue"], color="#D1495B", marker="o", linewidth=2.5, label="Revenue ($)")
    ax2.set_ylabel("Total Revenue ($)", color="#D1495B")
    ax2.grid(False)

    plt.title("Hourly Transaction Volume & Revenue Curve (06:00 - 20:59)", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "04_hourly_demand_curve.png"), dpi=300)
    plt.close()

    bucket_summary = (
        df.groupby("time_bucket")
        .agg(Transactions=("transaction_id", "count"), Revenue=("revenue", "sum"))
        .reindex(bucket_order)
        .fillna(0)
    )
    bucket_summary["Revenue_Share_%"] = (bucket_summary["Revenue"] / bucket_summary["Revenue"].sum() * 100).round(2)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(bucket_summary.index, bucket_summary["Revenue"], color=["#00798C", "#66A182", "#EDAE49", "#A0AEC0"])
    ax.set_title("Revenue Distribution by Time Bucket", fontsize=12, fontweight="bold")
    ax.set_ylabel("Total Revenue ($)")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "05_time_bucket_revenue.png"), dpi=300)
    plt.close()

    print("\n=== 3. TIME BUCKET SUMMARY ===")
    print(bucket_summary.round(2))

    # ==========================================================
    # 4. CROSS-LOCATION TEMPORAL HEATMAP
    # ==========================================================
    pivot_store_hour = df.pivot_table(
        index="store_location", columns="hour", values="revenue", aggfunc="sum", fill_value=0
    )

    fig, ax = plt.subplots(figsize=(13, 4.5))
    sns.heatmap(pivot_store_hour, cmap="YlGnBu", annot=True, fmt=".0f", cbar_kws={"label": "Total Revenue ($)"}, ax=ax)
    ax.set_title("Cross-Location Hourly Revenue Heatmap ($)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Store Location")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "06_store_hourly_heatmap.png"), dpi=300)
    plt.close()

    print("\nAll 6 high-resolution charts saved successfully to:", CHART_DIR)


if __name__ == "__main__":
    main()