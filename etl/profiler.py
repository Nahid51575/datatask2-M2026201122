# etl/profiler.py
import unicodedata
import pandas as pd
import config


def run_profiling():
    cust = pd.read_json(config.CUSTOMERS_FILE, lines=True)
    orders = pd.read_csv(config.ORDERS_FILE, keep_default_na=True)

    print("=== CUSTOMERS SHAPE ===", cust.shape)
    cust.info()
    print("\nCustomers isna():\n", cust.isna().sum())
    print("\nCustomers city value_counts():\n", cust["city"].value_counts(dropna=False))

    print("\n=== ORDERS SHAPE ===", orders.shape)
    orders.info()
    print("\nOrders isna():\n", orders.isna().sum())
    print("\nOrders status value_counts():\n", orders["status"].value_counts(dropna=False))

    # Maraqlı məsləhət #1: head() əvəzinə sample()
    print("\nOrders random sample (15):\n", orders.sample(15, random_state=1))

    # Maraqlı məsləhət #2: Unicode NFC yoxlaması
    sample_city = "Bakı"
    nfc_city = unicodedata.normalize("NFC", sample_city)
    print(f"\nUnicode byte check ('Bakı'): raw={sample_city.encode()}, nfc={nfc_city.encode()}")


if __name__ == "__main__":
    run_profiling()