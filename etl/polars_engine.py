# etl/polars_engine.py
import time
from datetime import date
import polars as pl
import config


def build_lazy_query() -> pl.LazyFrame:
    y, m, d = map(int, config.MAX_VALID_DATE.split("-"))
    cutoff = date(y, m, d)

    lf_cust = (
        pl.scan_ndjson(config.CUSTOMERS_FILE)
        .unique(subset=["customer_id"], keep="first")
        .with_columns(
            pl.col("city")
            .str.strip_chars()
            .str.to_lowercase()
            .replace(config.CITY_MAP)
            .alias("city")
        )
        .select(["customer_id", "city"])
    )

    lf_ord = (
        pl.scan_csv(config.ORDERS_FILE, null_values=["N/A"], infer_schema_length=10000)
        .unique(subset=["order_id"], keep="first")
        .with_columns([
            pl.col("amount").cast(pl.Float64, strict=False),
            pl.col("order_date").str.to_date("%d.%m.%Y", strict=False),
            pl.col("status").str.strip_chars().str.to_lowercase(),
        ])
        .filter(
            pl.col("amount").is_not_null()
            & (pl.col("amount") > 0)
            & pl.col("order_date").is_not_null()
            & (pl.col("order_date") <= cutoff)
            & (pl.col("status") == "completed")
        )
    )

    if config.DROP_OUTLIERS:
        lf_ord = lf_ord.filter(pl.col("amount") <= config.OUTLIER_THRESHOLD)

    join_type = "inner" if config.DROP_ORPHAN_ORDERS else "left"

    return (
        lf_ord.join(lf_cust, on="customer_id", how=join_type)
        .with_columns(
            pl.col("city").fill_null("Unknown"),
            pl.col("order_date").dt.month().alias("month"),
        )
        .group_by(["city", "month"])
        .agg(pl.col("amount").sum().round(2).alias("revenue"))
    )


def run_polars_pivot() -> tuple[pl.DataFrame, str]:
    lf = build_lazy_query()
    plan = lf.explain(optimized=True)
    agg_df = lf.collect()

    pivot = (
        agg_df.pivot(on="month", index="city", values="revenue")
        .fill_null(0.0)
        .sort("city")
    )
    month_cols = [str(m) for m in range(1, 13) if str(m) in pivot.columns]
    pivot = pivot.select(["city"] + month_cols)
    return pivot, plan


def benchmark(fn, runs: int = 3) -> tuple[float, list[float]]:
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        fn()
        times.append(round(time.perf_counter() - t0, 4))
    avg = round(sum(times) / len(times), 4)
    return avg, times