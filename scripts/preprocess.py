import os
import pandas as pd

RAW_PATH = os.path.join("data", "raw", "Afficionado Coffee Roasters.xlsx")
PROCESSED_PATH = os.path.join("data", "processed", "cleaned_coffee_sales.csv")


def main():
    print("1. Loading raw Excel dataset...")
    df = pd.read_excel(RAW_PATH, sheet_name="Transactions")
    print(f"   Raw shape: {df.shape[0]:,} rows x {df.shape[1]} columns")

    # 2. Data Validation Checks
    print("2. Running validation checks...")
    assert df.isnull().sum().sum() == 0, "Missing values detected!"
    assert df["transaction_id"].duplicated().sum() == 0, "Duplicate transaction IDs found!"
    assert (df["transaction_qty"] > 0).all(), "Non-positive transaction_qty found!"
    assert (df["unit_price"] > 0).all(), "Non-positive unit_price found!"

    # Validate HH:MM:SS time format
    time_td = pd.to_timedelta(df["transaction_time"].astype(str))
    assert time_td.notnull().all(), "Invalid timestamp format found!"

    # 3. Reconstruct transaction_date from daily clock resets (181 consecutive days in 2025)
    print("3. Reconstructing transaction dates & engineering temporal features...")
    day_index = (time_td.diff() < pd.Timedelta(0)).cumsum()
    df["transaction_date"] = pd.Timestamp("2025-01-01") + pd.to_timedelta(day_index, unit="D")

    # 4. Feature Engineering (as per project specification)
    df["revenue"] = (df["transaction_qty"] * df["unit_price"]).round(2)
    df["hour"] = time_td.dt.components["hours"]
    df["day_of_week"] = df["transaction_date"].dt.day_name()
    df["day_type"] = df["day_of_week"].apply(
        lambda d: "Weekend" if d in ["Saturday", "Sunday"] else "Weekday"
    )
    df["week_number"] = df["transaction_date"].dt.isocalendar().week.astype(int)
    df["month"] = df["transaction_date"].dt.month_name()

    def assign_time_bucket(h: int) -> str:
        if 6 <= h <= 11:
            return "Morning (6-11)"
        elif 12 <= h <= 16:
            return "Afternoon (12-16)"
        elif 17 <= h <= 21:
            return "Evening (17-21)"
        return "Late hours (22-5)"

    df["time_bucket"] = df["hour"].apply(assign_time_bucket)

    # 5. Export cleaned dataset
    os.makedirs(os.path.dirname(PROCESSED_PATH), exist_ok=True)
    df.to_csv(PROCESSED_PATH, index=False)

    print("\n--- PREPROCESSING SUMMARY ---")
    print(f"Saved file     : {PROCESSED_PATH}")
    print(f"Final shape    : {df.shape[0]:,} rows x {df.shape[1]} columns")
    print(f"Date range     : {df['transaction_date'].min().date()} to {df['transaction_date'].max().date()}")
    print(f"Total Revenue  : ${df['revenue'].sum():,.2f}")
    print(f"Total Quantity : {df['transaction_qty'].sum():,}")
    print("\nRevenue by Store:")
    print(df.groupby("store_location")["revenue"].agg(Transactions="count", Revenue="sum"))


if __name__ == "__main__":
    main()