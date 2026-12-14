# Qərar Jurnalı — M2026201122 (`2026201122`)

## Qərar 1: Məbləği boş (N/A) olan sifarişlərin silinməsi

- Təsir edən sətir sayı: `181` (dublikatlardan sonra; xam datada `182`)
- Qərar: Bu sətirlər dataset-dən silindi (`dropna`).
- Rədd edilən alternativ: Boş məbləğləri median və ya orta dəyərlə doldurmaq (`fillna`).
- Səbəb: `amount` əsas maliyyə göstəricisidir. Boş məbləğləri süni dəyərlərlə doldurmaq şəhər və ay üzrə gəlir hesablamalarında yanlış nəticələrə səbəb ola bilər.

## Qərar 2: Mənfi məbləğli sifarişlərin silinməsi

- Təsir edən sətir sayı: `318`
- Qərar: `amount <= 0` olan sətirlər silindi.
- Rədd edilən alternativ: `abs(amount)` ilə mənfi işarəni müsbətə çevirmək.
- Səbəb: Datada `refund` və ya `return` statusu yoxdur. Buna görə mənfi məbləğlərin geri qaytarma, yoxsa məlumat daxiletmə xətası olduğunu dəqiq müəyyən etmək mümkün deyil. Onları müsbətə çevirmək ümumi gəliri əsassız şəkildə artıra bilərdi.

## Qərar 3: Outlier-lərin (`amount > 1000.0`) işarələnib saxlanması

- Təsir edən sətir sayı: `107` (minimum `2925.00`, maksimum `114305.00`)
- Qərar: Bu sətirlər silinmədi, `is_outlier=True` sütunu ilə işarələnərək saxlanıldı (`config.py`-də `DROP_OUTLIERS = False`).
- Rədd edilən alternativ: `amount > 1000` olan bütün sətirləri dərhal silmək.
- Səbəb: Bu 107 qeyd ümumi tamamlanmış gəliri `1,349,804.59`-dan `2,594,939.59`-a yüksəldir. Bu məbləğlərin səhv olduğu təsdiqlənmədiyi üçün onları silmək düzgün olmazdı. Böyük məbləğli sifarişlər real B2B sifarişləri ola bilər. Buna görə qeydlər saxlanıldı və sonradan lazım gələrsə, `DROP_OUTLIERS = True` dəyişəni vasitəsilə silinə bilər.

## Qərar 4: Müştərisi tapılmayan sifarişlərin analitikadan çıxarılması

- Təsir edən sətir sayı: `881` (`_merge == "left_only"`)
- Qərar: `customers` cədvəlində qarşılığı olmayan (`customer_id > 2122`) sifarişlər analitik cədvəllərdən çıxarıldı.
- Rədd edilən alternativ: Bu sifarişləri `city = "Unknown"` olaraq saxlayıb pivot cədvəlinə əlavə etmək.
- Səbəb: Tapşırığın 4(a) hissəsində şəhərlər üzrə gəlir təhlili aparılmalıdır. Müştərisi tapılmayan sifarişlərin hansı şəhərə aid olduğunu müəyyən etmək mümkün deyil. Buna görə həmin sifarişlər analitikadan çıxarıldı. Bu qayda `config.py` daxilində `DROP_ORPHAN_ORDERS` dəyişəni ilə idarə olunur.

## Qərar 5: Email sütunu boş olan müştərilərin saxlanması

- Təsir edən sətir sayı: `92` (dublikatlardan sonra; xam datada `93`)
- Qərar: `email = None` olan müştəri sətirləri saxlanıldı.
- Rədd edilən alternativ: Email ünvanı boş olan müştəriləri silmək.
- Səbəb: Email məlumatı gəlirin və şəhər üzrə hesablamaların aparılması üçün vacib deyil. Bu müştəriləri silmək onların etibarlı sifarişlərinin də itirilməsinə səbəb ola bilərdi. Buna görə email məlumatı boş olsa da, müştəri qeydləri saxlanıldı.