import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Afficionado Coffee Roasters | Sales & Temporal Analytics",
    page_icon="☕",
    layout="wide",
)

DATA_PATH = os.path.join("data", "processed", "cleaned_coffee_sales.csv")
DOW_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
BUCKET_ORDER = ["Morning (6-11)", "Afternoon (12-16)", "Evening (17-21)", "Late hours (22-5)"]


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["transaction_date"])
    return df


def main():
    st.title("☕ Afficionado Coffee Roasters — Temporal Sales & Demand Analytics")
    st.caption("Interactive Decision-Support Dashboard for Staffing Optimization, Peak-Hour Planning & Store Performance (2025)")

    if not os.path.exists(DATA_PATH):
        st.error(f"Processed dataset not found at `{DATA_PATH}`. Run `python scripts/preprocess.py` first.")
        st.stop()

    df = load_data()

    # ==========================================================
    # SIDEBAR: USER CAPABILITIES (FILTERS & METRIC TOGGLE)
    # ==========================================================
    st.sidebar.header("🎛️ Dashboard Controls")

    all_stores = sorted(df["store_location"].unique().tolist())
    selected_stores = st.sidebar.multiselect(
        "1. Store Location Filter",
        options=all_stores,
        default=all_stores,
    )

    selected_days = st.sidebar.multiselect(
        "2. Day-of-Week Selector",
        options=DOW_ORDER,
        default=DOW_ORDER,
    )

    hour_range = st.sidebar.slider(
        "3. Hour-Range Slider (0 - 23)",
        min_value=0,
        max_value=23,
        value=(6, 20),
    )

    metric_mode = st.sidebar.radio(
        "4. Metric Toggle (Revenue vs. Quantity)",
        options=["Revenue ($)", "Quantity Sold"],
        index=0,
    )

    val_col = "revenue" if metric_mode == "Revenue ($)" else "transaction_qty"
    val_label = "Revenue ($)" if metric_mode == "Revenue ($)" else "Units Sold"

    # Apply filters
    filtered_df = df[
        (df["store_location"].isin(selected_stores))
        & (df["day_of_week"].isin(selected_days))
        & (df["hour"].between(hour_range[0], hour_range[1]))
    ]

    if filtered_df.empty:
        st.warning("No transactions match the current filter selection. Please adjust your sidebar filters.")
        st.stop()

    # ==========================================================
    # TOP KPI SUMMARY CARDS
    # ==========================================================
    total_rev = filtered_df["revenue"].sum()
    total_qty = int(filtered_df["transaction_qty"].sum())
    total_txns = len(filtered_df)
    peak_hour_val = filtered_df.groupby("hour")[val_col].sum().idxmax()
    peak_hour_str = f"{peak_hour_val:02d}:00 - {peak_hour_val:02d}:59"

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Revenue", f"${total_rev:,.2f}")
    k2.metric("Total Quantity Sold", f"{total_qty:,} units")
    k3.metric("Total Transactions", f"{total_txns:,}")
    k4.metric(f"Peak Hour ({metric_mode.split()[0]})", peak_hour_str)

    st.divider()

    # ==========================================================
    # 4 CORE DASHBOARD MODULES (TABS)
    # ==========================================================
    tab1, tab2, tab3, tab4 = st.tabs([
        "📈 Sales Trend Dashboard",
        "📅 Day-of-Week Performance",
        "⏰ Hourly Demand & Heatmaps",
        "🏪 Location Comparison Panels",
    ])

    # ----------------------------------------------------------
    # MODULE 1: OVERALL SALES TREND DASHBOARD
    # ----------------------------------------------------------
    with tab1:
        st.subheader(f"Daily & Weekly {val_label} Trends (Jan – Jun 2025)")

        daily_trend = (
            filtered_df.groupby("transaction_date")[val_col]
            .sum()
            .reset_index()
            .sort_values("transaction_date")
        )
        daily_trend["7-Day Moving Avg"] = daily_trend[val_col].rolling(7, min_periods=1).mean()

        fig_daily = go.Figure()
        fig_daily.add_trace(
            go.Scatter(
                x=daily_trend["transaction_date"],
                y=daily_trend[val_col],
                mode="lines",
                name=f"Daily {val_label}",
                line=dict(color="#94A3B8", width=1.3),
                opacity=0.65,
            )
        )
        fig_daily.add_trace(
            go.Scatter(
                x=daily_trend["transaction_date"],
                y=daily_trend["7-Day Moving Avg"],
                mode="lines",
                name="7-Day Moving Average",
                line=dict(color="#0F766E", width=2.8),
            )
        )
        fig_daily.update_layout(
            xaxis_title="Date",
            yaxis_title=val_label,
            hovermode="x unified",
            height=400,
        )
        st.plotly_chart(fig_daily, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1:
            weekly_trend = (
                filtered_df.groupby("week_number")
                .agg(Metric_Sum=(val_col, "sum"), Transactions=("transaction_id", "count"))
                .reset_index()
            )
            fig_weekly = px.bar(
                weekly_trend,
                x="week_number",
                y="Metric_Sum",
                title=f"Weekly {val_label} Aggregation (ISO Week)",
                labels={"week_number": "Week Number (2025)", "Metric_Sum": val_label},
                color_discrete_sequence=["#1E3A8A"],
            )
            fig_weekly.update_layout(height=360)
            st.plotly_chart(fig_weekly, use_container_width=True)

        with c2:
            bucket_df = (
                filtered_df.groupby("time_bucket")[val_col]
                .sum()
                .reindex(BUCKET_ORDER)
                .fillna(0)
                .reset_index()
            )
            fig_bucket = px.pie(
                bucket_df,
                names="time_bucket",
                values=val_col,
                title=f"{val_label} Share by Time Bucket",
                hole=0.42,
                color_discrete_sequence=["#0F766E", "#3B82F6", "#F59E0B", "#94A3B8"],
            )
            fig_bucket.update_layout(height=360)
            st.plotly_chart(fig_bucket, use_container_width=True)

    # ----------------------------------------------------------
    # MODULE 2: DAY-OF-WEEK PERFORMANCE CHARTS
    # ----------------------------------------------------------
    with tab2:
        st.subheader(f"Day-of-Week & Weekday vs. Weekend {val_label} Analysis")

        daily_dow = (
            filtered_df.groupby(["transaction_date", "day_of_week", "day_type"])
            .agg(Daily_Metric=(val_col, "sum"), Daily_Txns=("transaction_id", "count"))
            .reset_index()
        )
        dow_avg = (
            daily_dow.groupby("day_of_week")
            .agg(Avg_Daily_Metric=("Daily_Metric", "mean"), Avg_Daily_Txns=("Daily_Txns", "mean"))
            .reindex([d for d in DOW_ORDER if d in selected_days])
            .reset_index()
        )

        col_a, col_b = st.columns([1.4, 1])
        with col_a:
            fig_dow = px.bar(
                dow_avg,
                x="day_of_week",
                y="Avg_Daily_Metric",
                text_auto=".1f",
                title=f"Average Daily {val_label} by Day of Week",
                labels={"day_of_week": "Day of Week", "Avg_Daily_Metric": f"Avg {val_label} / Day"},
                color="Avg_Daily_Metric",
                color_continuous_scale="Teal",
            )
            fig_dow.update_layout(height=400, coloraxis_showscale=False)
            st.plotly_chart(fig_dow, use_container_width=True)

        with col_b:
            daytype_avg = (
                daily_dow.groupby("day_type")
                .agg(Avg_Daily_Metric=("Daily_Metric", "mean"), Avg_Daily_Txns=("Daily_Txns", "mean"))
                .reset_index()
            )
            fig_dt = px.bar(
                daytype_avg,
                x="day_type",
                y="Avg_Daily_Metric",
                text_auto=".1f",
                title=f"Weekday vs. Weekend (Avg {val_label} / Day)",
                labels={"day_type": "Day Type", "Avg_Daily_Metric": f"Avg {val_label} / Day"},
                color="day_type",
                color_discrete_map={"Weekday": "#1E3A8A", "Weekend": "#D97706"},
            )
            fig_dt.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig_dt, use_container_width=True)

    # ----------------------------------------------------------
    # MODULE 3: HOURLY DEMAND CURVE & HEATMAPS
    # ----------------------------------------------------------
    with tab3:
        st.subheader(f"Hourly Demand Curve & Day × Hour Heatmap ({val_label})")

        hourly_df = (
            filtered_df.groupby("hour")
            .agg(Metric_Val=(val_col, "sum"), Transactions=("transaction_id", "count"))
            .reset_index()
        )
        fig_hr = px.area(
            hourly_df,
            x="hour",
            y="Metric_Val",
            markers=True,
            title=f"Hourly {val_label} Curve Across Selected Window",
            labels={"hour": "Hour of Day (0 - 23)", "Metric_Val": val_label},
            color_discrete_sequence=["#0F766E"],
        )
        fig_hr.update_xaxes(dtick=1)
        fig_hr.update_layout(height=360)
        st.plotly_chart(fig_hr, use_container_width=True)

        # Day x Hour Heatmap
        active_days = [d for d in DOW_ORDER if d in selected_days]
        heatmap_dow_hr = (
            filtered_df.pivot_table(
                index="day_of_week",
                columns="hour",
                values=val_col,
                aggfunc="sum",
                fill_value=0,
            )
            .reindex(active_days)
        )
        fig_hm1 = px.imshow(
            heatmap_dow_hr,
            labels=dict(x="Hour of Day", y="Day of Week", color=val_label),
            aspect="auto",
            color_continuous_scale="YlGnBu",
            title=f"Day of Week × Hour Demand Heatmap ({val_label})",
        )
        fig_hm1.update_xaxes(dtick=1)
        fig_hm1.update_layout(height=380)
        st.plotly_chart(fig_hm1, use_container_width=True)

    # ----------------------------------------------------------
    # MODULE 4: LOCATION COMPARISON PANELS
    # ----------------------------------------------------------
    with tab4:
        st.subheader(f"Cross-Location Temporal Comparison ({val_label})")

        # Store x Hour Heatmap
        heatmap_store_hr = filtered_df.pivot_table(
            index="store_location",
            columns="hour",
            values=val_col,
            aggfunc="sum",
            fill_value=0,
        )
        fig_hm2 = px.imshow(
            heatmap_store_hr,
            labels=dict(x="Hour of Day", y="Store Location", color=val_label),
            aspect="auto",
            color_continuous_scale="Viridis",
            title=f"Store Location × Hour Heatmap ({val_label})",
        )
        fig_hm2.update_xaxes(dtick=1)
        fig_hm2.update_layout(height=320)
        st.plotly_chart(fig_hm2, use_container_width=True)

        # Overlaid Hourly Curves by Store
        store_hr_line = (
            filtered_df.groupby(["store_location", "hour"])[val_col]
            .sum()
            .reset_index()
        )
        fig_store_line = px.line(
            store_hr_line,
            x="hour",
            y=val_col,
            color="store_location",
            markers=True,
            title=f"Hourly {val_label} Trajectory by Store Location",
            labels={"hour": "Hour of Day", val_col: val_label, "store_location": "Store Location"},
        )
        fig_store_line.update_xaxes(dtick=1)
        fig_store_line.update_layout(height=380)
        st.plotly_chart(fig_store_line, use_container_width=True)

        # Store Summary Table
        store_summary = (
            filtered_df.groupby("store_location")
            .agg(
                Transactions=("transaction_id", "count"),
                Units_Sold=("transaction_qty", "sum"),
                Total_Revenue=("revenue", "sum"),
                Avg_Order_Value=("revenue", "mean"),
            )
            .round(2)
            .reset_index()
        )
        st.markdown("**Store Performance Summary Table**")
        st.dataframe(store_summary, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()