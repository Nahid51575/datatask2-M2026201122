# etl/cleaner.py
import re
import unicodedata
import pandas as pd
import config


def _normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", str(phone))
    if digits.startswith("994"):
        digits = digits[3:]
    elif digits.startswith("0"):
        digits = digits[1:]
    return f"+994{digits}"


def clean_customers(log_rows: list) -> pd.DataFrame:
    df = pd.read_json(config.CUSTOMERS_FILE, lines=True)

    # 1. Unikallıq: dublikat customer_id-ləri sil
    before = len(df)
    df = df.drop_duplicates(subset=["customer_id"], keep="first").copy()
    log_rows.append({
        "addım": "customers_drop_duplicates",
        "əvvəl_sətir": before,
        "sonra_sətir": len(df),
        "təsir_edən_sətir": before - len(df),
        "səbəb": "Unikallıq: eyni customer_id dublikatları silindi",
    })

    # 2. Ardıcıllıq: şəhər adlarının standartlaşdırılması
    clean_city = (
        df["city"]
        .astype(str)
        .map(lambda s: unicodedata.normalize("NFC", s).strip().lower())
        .map(config.CITY_MAP)
    )
    changed_cities = int((df["city"] != clean_city).sum())
    df["city"] = clean_city
    log_rows.append({
        "addım": "customers_standardize_city",
        "əvvəl_sətir": len(df),
        "sonra_sətir": len(df),
        "təsir_edən_sətir": changed_cities,
        "səbəb": "Ardıcıllıq: şəhər adları vahid formata salındı",
    })

    # 3. Ardıcıllıq: telefon nömrələrinin standartlaşdırılması
    df["phone"] = df["phone"].map(_normalize_phone)
    log_rows.append({
        "addım": "customers_standardize_phone",
        "əvvəl_sətir": len(df),
        "sonra_sətir": len(df),
        "təsir_edən_sətir": len(df),
        "səbəb": "Ardıcıllıq: telefonlar +994XXXXXXXXX formatına çevrildi",
    })

    # 4. Tamlıq: boş email-lər saxlandı
    missing_emails = int(df["email"].isna().sum())
    log_rows.append({
        "addım": "customers_keep_null_email",
        "əvvəl_sətir": len(df),
        "sonra_sətir": len(df),
        "təsir_edən_sətir": missing_emails,
        "səbəb": "Tamlıq: email analitika üçün kritik deyil, sətirlər saxlandı",
    })

    return df
def clean_orders(log_rows: list) -> pd.DataFrame:
    df = pd.read_csv(config.ORDERS_FILE, keep_default_na=True)

    # 1. Unikallıq: dublikat order_id-ləri sil
    before = len(df)
    df = df.drop_duplicates(subset=["order_id"], keep="first").copy()
    log_rows.append({
        "addım": "orders_drop_duplicates",
        "əvvəl_sətir": before,
        "sonra_sətir": len(df),
        "təsir_edən_sətir": before - len(df),
        "səbəb": "Unikallıq: eyni order_id təkrarları silindi",
    })

    # 2. Tamlıq: N/A məbləğləri sil
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    before = len(df)
    df = df.dropna(subset=["amount"]).copy()
    log_rows.append({
        "addım": "orders_drop_na_amount",
        "əvvəl_sətir": before,
        "sonra_sətir": len(df),
        "təsir_edən_sətir": before - len(df),
        "səbəb": "Tamlıq: məbləği N/A olan sifarişlər silindi",
    })

    # 3. Düzgünlük: mənfi və sıfır məbləğləri sil
    before = len(df)
    df = df[df["amount"] > 0].copy()
    log_rows.append({
        "addım": "orders_drop_negative_amount",
        "əvvəl_sətir": before,
        "sonra_sətir": len(df),
        "təsir_edən_sətir": before - len(df),
        "səbəb": "Düzgünlük: mənfi məbləğli qeydlər etibarsızdır",
    })

    # 4. Vaxtında olma: gələcək tarixləri (> 2026-12-31) sil
    df["order_date"] = pd.to_datetime(df["order_date"], format="%d.%m.%Y", errors="coerce")
    before = len(df)
    cutoff = pd.Timestamp(config.MAX_VALID_DATE)
    df = df[df["order_date"].notna() & (df["order_date"] <= cutoff)].copy()
    log_rows.append({
        "addım": "orders_drop_future_dates",
        "əvvəl_sətir": before,
        "sonra_sətir": len(df),
        "təsir_edən_sətir": before - len(df),
        "səbəb": f"Vaxtında olma: {config.MAX_VALID_DATE} tarixindən sonrakı (2027) xətalı tarixlər silindi",
    })

    # 5. Ardıcıllıq: status normallaşdırma
    norm_status = df["status"].astype(str).str.strip().str.lower()
    changed_status = int((df["status"] != norm_status).sum())
    df["status"] = norm_status
    log_rows.append({
        "addım": "orders_normalize_status",
        "əvvəl_sətir": len(df),
        "sonra_sətir": len(df),
        "təsir_edən_sətir": changed_status,
        "səbəb": "Ardıcıllıq: 'Completed' dəyərləri 'completed' formatına salındı",
    })

    # 6. Dəqiqlik: outlier-lər (amount > 1000)
    df["is_outlier"] = df["amount"] > config.OUTLIER_THRESHOLD
    outlier_count = int(df["is_outlier"].sum())
    before = len(df)
    if config.DROP_OUTLIERS:
        df = df[~df["is_outlier"]].copy()
        reason = f"Dəqiqlik: amount > {config.OUTLIER_THRESHOLD} anomaliyaları silindi"
    else:
        reason = f"Dəqiqlik: amount > {config.OUTLIER_THRESHOLD} qeydləri is_outlier=True ilə işarələnib saxlandı"
    log_rows.append({
        "addım": "orders_handle_outliers",
        "əvvəl_sətir": before,
        "sonra_sətir": len(df),
        "təsir_edən_sətir": outlier_count,
        "səbəb": reason,
    })

    return df
def merge_datasets(orders: pd.DataFrame, customers: pd.DataFrame, log_rows: list) -> pd.DataFrame:
    merged = orders.merge(
        customers,
        on="customer_id",
        how="left",
        validate="many_to_one",
        indicator=True,
    )

    merge_counts = merged["_merge"].value_counts().to_dict()
    orphan_count = int(merge_counts.get("left_only", 0))
    before = len(merged)

    if config.DROP_ORPHAN_ORDERS:
        merged = merged[merged["_merge"] == "both"].copy()
        reason = "Dəqiqlik (referential integrity): müştərisi tapılmayan yetim sifarişlər analitikadan çıxarıldı"
    else:
        merged["city"] = merged["city"].fillna("Unknown")
        reason = "Yetim sifarişlər city='Unknown' olaraq saxlandı"

    log_rows.append({
        "addım": "merge_drop_orphan_orders" if config.DROP_ORPHAN_ORDERS else "merge_keep_orphan_orders",
        "əvvəl_sətir": before,
        "sonra_sətir": len(merged),
        "təsir_edən_sətir": orphan_count,
        "səbəb": reason,
    })

    return merged.drop(columns=["_merge"]), merge_counts


def run_cleaning_pipeline():
    log_rows = []
    customers = clean_customers(log_rows)
    orders = clean_orders(log_rows)
    merged, merge_counts = merge_datasets(orders, customers, log_rows)

    log_df = pd.DataFrame(log_rows)
    log_df.to_csv("cleaning_log.csv", index=False, encoding="utf-8")
    return merged, log_df, merge_counts
if __name__ == "__main__":
    merged_df, log_df, merge_counts = run_cleaning_pipeline()
    print("Merge indicator nəticəsi:", merge_counts)
    print("Son birləşmiş shape:", merged_df.shape)
    print(log_df.to_markdown(index=False))