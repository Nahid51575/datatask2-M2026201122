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


if __name__ == "__main__":
    logs = []
    clean_df = clean_customers(logs)
    print("Təmiz customers shape:", clean_df.shape)
    print(pd.DataFrame(logs).to_markdown(index=False))