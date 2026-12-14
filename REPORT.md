# Həftə 2 Hesabatı (`REPORT.md`) — Tələbə ID: 2026201233

## 1. Sətir sayları (başlanğıc və son)
- **Sifarişlər (`orders_2026201233.csv`):** başlanğıcda **61 582** sətir, təmizləmədən sonra **60 481** sətir (ümumi **1 101** sətir silindi: 349 dublikat + 173 boş `amount` + 326 mənfi `amount` + 110 `amount > 1000` + 143 gələcək tarix).
- **Müştərilər (`customers_2026201233.jsonl`):** başlanğıcda **2 257** sətir, dublikat silindikdən sonra **2 233** unikal müştəri (24 dublikat silindi).
- **Birləşdirmə (`left join`):** **60 481** sifarişdən **59 693**-ü müştəri ilə uyğunlaşdı (`both`), **788**-i uyğunlaşmadı (`left_only`, şəhəri `"Naməlum"` edildi; tamamlanmış gəlirdə payı `18441.89` / `1.35%`).

## 2. Atılan sətir qruplarının səbəbi
- **`orders_dublikat` (349 sətir):** Eyni sifariş sətiri təkrar qeydə alınıb.
- **`customers_dublikat` (24 sətir):** Eyni müştəri sətiri təkrarlanıb (`customer_id` unikallığını təmin etmək üçün silindi).
- **`boş_məbləğ` (173 sətir):** `amount` dəyəri yoxdur (`NaN` / `N/A`); gəlir dəyəri naməlumdur.
- **`mənfi_məbləğ` (326 sətir):** `amount < 0`; satış məbləği mənfi ola bilməz.
- **`outlier_məbləğ` (110 sətir):** `amount > 1000`; anomaliya/səhv giriş kimi çıxarılıb.
- **`gələcək_tarix` (143 sətir):** `order_date > 2026-12-31` (`15.03.2027`); 2026 dövründən kənardır.

## 3. Outlier-lərin silinməsinin əsası
Təmizlənmiş sifarişlərdə `amount` üzrə median (`0.50` kvantil) **32.925**, `0.99` kvantil **225.1205**, `0.999` kvantil **16196.355**, maksimum isə **126850.0**-dır. `1000` həddindən yuxarı 110 sətir əsas kütlədən kəskin ayrıldığı və orta/ümumi gəlir göstəricilərini şişirtdiyi üçün silinib.

## 4. `pandas` və `Polars` sürət fərqi
Eyni təmizləmə və şəhər × ay tamamlanmış gəlir aqreqasiyası (60 qrup, ümumi cəm **1366375.89**, nəticələr eyni: `True`) 3 ölçmənin ortasına görə **pandas ilə `0.065 s`**, **Polars lazy API ilə `0.022 s`** çəkdi — Polars **0.043 s** daha tez icra olundu (təxminən **2.95×** sürətli).

## 5. Maraqlı məsləhətlərdən öyrəndiyim (1 cümlə)
`df.sample(8, random_state=1)` ilə təsadüfi sətirlərə baxmaq və `lf.explain()` ilə Polars lazy planını yoxlamaq yalnız `head()`-ə baxmaqdan daha etibarlıdır, çünki aralıqdakı format/status fərqlərini və sorğu optimallaşdırmasını əvvəlcədən görməyə imkan verir.
