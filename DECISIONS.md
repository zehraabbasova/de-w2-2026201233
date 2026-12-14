# Qərar jurnalı (`DECISIONS.md`) — ID: 2026201233

1. **Boş məbləğlər (`amount` = `NaN` / `N/A`, 173 sətir)**
   - **Qərar:** Həmin sətirləri silmək.
   - **Rədd edilən alternativ:** Orta və ya median məbləğlə doldurmaq.
   - **Səbəb:** Gəlir məbləğini uydurmaq/təxmin etmək maliyyə hesabatını təhrif edir; boş məbləğli sifarişlər silindi.

2. **Mənfi məbləğlər (`amount < 0`, 326 sətir) və kəskin outlier-lər (`amount > 1000`, 110 sətir)**
   - **Qərar:** Mənfi məbləğli sətirləri və `1000`-dən böyük məbləğləri silmək (`0.50` kvantil `32.925`, `0.99` kvantil `225.1205`, maksimum `126850.0`).
   - **Rədd edilən alternativ:** Mənfi dəyərlərin modulunu (`abs`) almaq və ya `1000`-dən yuxarı məbləğləri saxlamaq.
   - **Səbəb:** Satış məbləği mənfi ola bilməz; `1000`-dən yuxarı dəyərlər paylanmanın 99%-indən (`225.12`) qat-qat kənar olduğu üçün generator/giriş xətası kimi qiymətləndirilib silindi.

3. **2027-ci il tarixləri (`15.03.2027`, 143 sətir) və 14.12.2026-dan sonrakı 2026 tarixləri (2504 sətir)**
   - **Qərar:** `2026-12-31`-dən sonrakı (2027-ci il) 143 sətri silmək; 2026-cı ilin `14.12.2026`-dan sonrakı 2504 sətrini saxlamaq.
   - **Rədd edilən alternativ:** `14.12.2026`-dan sonrakı bütün tarixləri silmək və ya 2027 tarixlərini 2026-ya çevirmək.
   - **Səbəb:** Dataset 2026-cı ilə aiddir, 2027 açıq səhvdir; 2026 daxilindəki sonrakı tarixlər sintetik test datasının il üzrə paylanmasının tərkib hissəsidir.

4. **Müştərisi tapılmayan sifarişlər (`_merge == "left_only"`, 788 sətir)**
   - **Qərar:** Sətirləri silməmək, `city` sütununu `"Naməlum"` ilə doldurmaq.
   - **Rədd edilən alternativ:** `inner join` edib müştərisi olmayan sifarişləri silmək.
   - **Səbəb:** Sifariş qeydi mövcuddur; onu silmək tamamlanmış gəlirdən `18441.89` (`1.35%`) məbləği itirməyə səbəb olardı.
