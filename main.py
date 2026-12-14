# main.py
import config
from etl.cleaner import run_cleaning_pipeline
from etl.analytics import run_analytics, build_pivot
from etl.polars_engine import run_polars_pivot, benchmark


def _pandas_end_to_end():
    merged, _, _ = run_cleaning_pipeline()
    return build_pivot(merged)


def main():
    print(f"=== Pipeline Start | Student ID: {config.STUDENT_CODE} ({config.STUDENT_ID}) ===")
    merged, _, merge_counts = run_cleaning_pipeline()
    stats = run_analytics(merged)

    polars_pivot, explain_plan = run_polars_pivot()

    # pandas və Polars nəticələrinin xana-xana eyniliyini yoxla
    pd_piv = stats["pivot"]
    pl_as_pd = polars_pivot.to_pandas().set_index("city")
    pl_as_pd.columns = [int(c) for c in pl_as_pd.columns]
    max_diff = (pd_piv - pl_as_pd).abs().to_numpy().max()

    pandas_total = stats["total_completed_revenue"]
    polars_total = round(float(pl_as_pd.to_numpy().sum()), 2)
    assert max_diff < 0.02, f"Pivot fərqi tapıldı: max_diff={max_diff}"

    print(f"Final sətir sayı: {len(merged)} | Merge: {merge_counts}")
    print(f"[OK] pandas ({pandas_total}) == Polars ({polars_total}) | max xana fərqi: {max_diff:.4f}")

    # 3 ölçmənin ortası
    t_pd_avg, t_pd_runs = benchmark(_pandas_end_to_end, runs=3)
    t_pl_avg, t_pl_runs = benchmark(run_polars_pivot, runs=3)
    speedup = round(t_pd_avg / t_pl_avg, 2) if t_pl_avg > 0 else 0

    print(f"pandas (3 ölçmə): {t_pd_runs} -> orta: {t_pd_avg}s")
    print(f"Polars (3 ölçmə): {t_pl_runs} -> orta: {t_pl_avg}s")
    print(f"Sürət fərqi: Polars {speedup}x daha sürətlidir")

    print("\n--- Polars Optimized Plan (explain) ---")
    print(explain_plan)


if __name__ == "__main__":
    main()