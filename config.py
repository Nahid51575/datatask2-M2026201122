# config.py
STUDENT_ID = 2026201122
STUDENT_CODE = "M2026201122"

CUSTOMERS_FILE = f"customers_{STUDENT_ID}.jsonl"
ORDERS_FILE = f"orders_{STUDENT_ID}.csv"

# Şifahi müdafiədə müəllim qaydanı dəyişsə, yalnız bunları dəyişmək kifayətdir
MAX_VALID_DATE = "2026-12-31"
OUTLIER_THRESHOLD = 1000.0
DROP_OUTLIERS = False          # False -> flag saxlayır, True -> outlier-ləri silir
DROP_ORPHAN_ORDERS = True      # True -> müştərisi olmayan sifarişləri analitikadan çıxarır
MEDIAN_COMPLETED_ONLY = False  # False -> bütün uyğun sifarişlər, True -> yalnız completed

CITY_MAP = {
    "bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
    "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran", "lankaran": "Lənkəran",
}