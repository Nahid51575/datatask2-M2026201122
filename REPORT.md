# Həftə 2 — Çirkli Datanın Təmizlənməsi Hesabatı

- Tələbə ID: `M2026201122` (generator arqumenti: `2026201122`)
- Qrup: `M656a`

## 1. Başlanğıc və son sətir sayları

| Cədvəl | Başlanğıc sətir | Son sətir | Atılan sətir |
| :--- | ---: | ---: | ---: |
| `customers_2026201122.jsonl` | 2,145 | 2,122 | 23 |
| `orders_2026201122.csv` -> Birləşmiş cədvəl | 61,475 | 59,608 | 1,867 |

## 2. Altı keyfiyyət ölçüsü və atılan sətirlərin səbəbləri

| Keyfiyyət ölçüsü | Tapılan problem | Sayı | Tətbiq edilən əməliyyat |
| :--- | :--- | ---: | :--- |
| Unikallıq | Dublikat `customer_id` (`23`) və dublikat `order_id` (`353`) | 376 | `drop_duplicates(keep="first")` ilə silindi |
| Tamlıq | Boş `amount` (`N/A`: `181`) və boş `email` (`92`) | 273 | `N/A` məbləğli `181` sifariş silindi; `92` müştəri saxlandı |
| Düzgünlük | Mənfi məbləğli sifarişlər (`amount <= 0`) | 318 | Etibarsız maliyyə qeydi kimi silindi |
| Vaxtında olma | Gələcək tarixli sifarişlər (`15.03.2027 > 2026-12-31`) | 134 | Hesabat dövründən kənar xətalı tarix kimi silindi |
| Ardıcıllıq | Qeyri-standart şəhər (`1,283`), `Completed` status (`15,154`), qarışıq telefon (`2,122`) | 18,559 | Vahid formata salındı (sətir itkisi yoxdur) |
| Dəqiqlik | `amount > 1000` outlier-lər (`107`) və müştərisi tapılmayan yetim sifarişlər (`881`) | 988 | `881` yetim sifariş çıxarıldı; `107` outlier `is_outlier=True` ilə işarələndi |

Bütün mərhələlərdə sətir sayında baş verən dəyişikliklər `cleaning_log.csv` faylında qeyd olunub.

## 3. Outlier qərarının əsası

`orders` cədvəlində sifarişlərin böyük hissəsinin məbləği `1000` və ya daha az olduğu halda, `107` sifarişdə xeyli yüksək məbləğlər müşahidə olunub (`2925.00` – `114305.00`). Bu qeydləri silmək əvəzinə `is_outlier=True` sütunu ilə işarələyib saxladım.

Bunun səbəbi həmin məbləğlərin mütləq səhv məlumat olduğunu demək mümkün olmamasıdır. Onlar real və böyük həcmli B2B sifarişləri də ola bilər. Beləliklə, məlumat itkisinə yol verilmədi. Gələcəkdə bu sifarişləri analizdən çıxarmaq lazım olsa, `config.py` daxilində `DROP_OUTLIERS = True` dəyişmək kifayətdir.

## 4. Analitik nəticələr

- Ümumi tamamlanmış gəlir (`completed`): `2,594,939.59`
- Ən çox gəlir əldə edilən şəhər: `Sumqayıt` (`739,462.48`)
- Ən çox gəlir əldə edilən ay: `8-ci ay` (`515,472.42`)
- Ən yüksək şəhər və ay cütlüyü: `Sumqayıt, 8-ci ay` (`247,764.62`)
- 1-ci və 2-ci sifariş arasındakı günlərin medianası: `8.0` gün (bütün uyğun sifarişlər üzrə)

## 5. pandas və Polars (Lazy API) müqayisəsi

Hər iki mühərriklə aparılan hesablamalarda eyni nəticə alındı: `2,594,939.59`. Nəticələr arasında maksimum xana fərqi `0.0000` oldu.

Üç ölçmənin orta göstəriciləri aşağıdakı kimidir:

| Mühərrik | 3 ölçmə (saniyə) | Orta müddət | Sürət fərqi |
| :--- | :--- | ---: | ---: |
| pandas | `0.0967`, `0.0836`, `0.0874` | `0.0892 s` | `1.00x` |
| Polars (Lazy API) | `0.0342`, `0.0329`, `0.0336` | `0.0336 s` | 2.65x sürətli |

### Polars `explain(optimized=True)` çıxışı

```text
AGGREGATE[maintain_order: false]
  [col("amount").sum().round().alias("revenue")] BY [col("city"), col("month")]
  FROM
  simple π 3/3 ["city", "month", "amount"]
     WITH_COLUMNS:
     [col("city").fill_null(["Unknown"]), col("order_date").dt.month().alias("month")]
      simple π 3/3 ["order_date", "amount", "city"]
        INNER JOIN:
        LEFT PLAN ON: [col("customer_id")]
          simple π 3/3 ["order_date", "amount", ... 1 other column]
            FILTER (((col("amount") > 0.0) & (col("order_date") <= 2026-12-31)) & (col("status") == "completed"))
            FROM
              simple π 4/4 ["order_date", "amount", ... 2 other columns]
                 WITH_COLUMNS:
                 [col("amount").cast(Float64), col("order_date").str.strptime(["raise"]), col("status").str.strip_chars([null]).str.to_lowercase()]
                  simple π 4/4 ["customer_id", "order_date", ... 2 other columns]
                    UNIQUE[maintain_order: false, keep_strategy: First] BY Some(["order_id"])
                      simple π 5/5 ["customer_id", "order_date", ... 3 other columns]
                        Csv SCAN [orders_2026201122.csv]
                        PROJECT 5/5 COLUMNS
                        ESTIMATED ROWS: 66435
        RIGHT PLAN ON: [col("customer_id")]
           WITH_COLUMNS:
           [col("city").str.strip_chars([null]).str.to_lowercase().replace([["bakı", "baku", … "lankaran"], ["Bakı", "Bakı", … "Lənkəran"]])]
            UNIQUE[maintain_order: false, keep_strategy: First] BY Some(["customer_id"])
              NDJson SCAN [customers_2026201122.jsonl]
              PROJECT 2/4 COLUMNS
        END INNER JOIN
```