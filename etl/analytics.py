# etl/analytics.py
import pandas as pd
import config
from etl.cleaner import run_cleaning_pipeline


def build_pivot(df: pd.DataFrame) -> pd.DataFrame:
    completed = df[df["status"] == "completed"].copy()
    completed["month"] = completed["order_date"].dt.month
    pivot = (
        completed.pivot_table(
            index="city",
            columns="month",
            values="amount",
            aggfunc="sum",
            fill_value=0.0,
        )
        .round(2)
        .sort_index()
    )
    return pivot


def median_days_first_to_second(df: pd.DataFrame) -> float:
    sub = df[df["status"] == "completed"] if config.MEDIAN_COMPLETED_ONLY else df
    ordered = sub.sort_values(["customer_id", "order_date", "order_id"]).copy()
    ordered["ord_rank"] = ordered.groupby("customer_id").cumcount() + 1
    first_two = (
        ordered[ordered["ord_rank"].isin([1, 2])]
        .pivot(index="customer_id", columns="ord_rank", values="order_date")
        .dropna()
    )
    return float((first_two[2] - first_two[1]).dt.days.median())


def duplicate_customer_revenue_impact(clean_merged: pd.DataFrame) -> dict:
    # Maraqlı sual: dublikat müştərilər silinməsəydi gəlir necə dəyişərdi?
    raw_cust = pd.read_json(config.CUSTOMERS_FILE, lines=True)
    clean_orders_only = clean_merged[["order_id", "customer_id", "status", "amount"]]
    bad_join = clean_orders_only.merge(raw_cust, on="customer_id", how="inner")

    clean_rev = round(float(clean_merged[clean_merged["status"] == "completed"]["amount"].sum()), 2)
    inflated_rev = round(float(bad_join[bad_join["status"] == "completed"]["amount"].sum()), 2)
    return {
        "clean_revenue": clean_rev,
        "inflated_revenue": inflated_rev,
        "phantom_diff": round(inflated_rev - clean_rev, 2),
    }


def run_analytics(df: pd.DataFrame) -> dict:
    pivot = build_pivot(df)
    city_totals = pivot.sum(axis=1)
    month_totals = pivot.sum(axis=0)
    best_pair = pivot.stack()

    return {
        "pivot": pivot,
        "total_completed_revenue": round(float(city_totals.sum()), 2),
        "top_city": (city_totals.idxmax(), round(float(city_totals.max()), 2)),
        "top_month": (int(month_totals.idxmax()), round(float(month_totals.max()), 2)),
        "top_city_month": (best_pair.idxmax(), round(float(best_pair.max()), 2)),
        "median_days_1_to_2": median_days_first_to_second(df),
        "dup_impact": duplicate_customer_revenue_impact(df),
    }


if __name__ == "__main__":
    merged_df, _, _ = run_cleaning_pipeline()
    stats = run_analytics(merged_df)

    print("\n--- 4(a) Şəhər × Ay Gəlir Pivot (completed) ---")
    print(stats["pivot"].to_markdown())
    print(f"\nÜmumi tamamlanmış gəlir: {stats['total_completed_revenue']}")
    print(f"4(b) 1-ci -> 2-ci sifariş median gün: {stats['median_days_1_to_2']}")
    print(f"4(c) Ən çox gəlirli şəhər: {stats['top_city']}")
    print(f"4(c) Ən çox gəlirli ay: {stats['top_month']}")
    print(f"4(c) Ən çox gəlirli (şəhər, ay): {stats['top_city_month']}")
    print(f"Dublikat müştəri təsiri: {stats['dup_impact']}")