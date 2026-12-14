import atexit
import pandas as pd

ID = "2026201233"
orders = pd.read_csv(f"data/orders_{ID}.csv")
customers = pd.read_json(f"data/customers_{ID}.jsonl", lines=True)
log = []

def add_log(step, before, after, affected, reason):
    log.append({"addım": step, "əvvəl_sətir": before, "sonra_sətir": after,
                "təsir_edən_sətir": affected, "səbəb": reason})
    print(f"{step}: {before} -> {after} (təsir: {affected})")

@atexit.register
def save_log():
    pd.DataFrame(log).to_csv("cleaning_log.csv", index=False, encoding="utf-8")

# 1. Unikallıq: təkrar sətirlər
n = len(orders)
orders = orders.drop_duplicates()
add_log("orders_dublikat", n, len(orders), n - len(orders), "eyni sifariş iki dəfə yazılıb")

n = len(customers)
customers = customers.drop_duplicates()
add_log("customers_dublikat", n, len(customers), n - len(customers), "eyni müştəri iki dəfə yazılıb")

# 2. Ardıcıllıq: şəhər adları
city_map = {"bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
            "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
            "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
            "lənkəran": "Lənkəran", "lankaran": "Lənkəran"}
new_city = customers["city"].str.strip().str.lower().map(city_map)
assert new_city.notna().all(), "tanınmayan şəhər var"
changed = int((new_city != customers["city"]).sum())
customers = customers.assign(city=new_city)
add_log("şəhər_adları", len(customers), len(customers), changed, "eyni şəhər müxtəlif cür yazılıb")

# 3. Ardıcıllıq: status
new_status = orders["status"].str.lower()
changed = int((new_status != orders["status"]).sum())
orders = orders.assign(status=new_status)
add_log("status_registr", len(orders), len(orders), changed, "Completed və completed eyni statusdur")

print(customers["city"].value_counts())
print(orders["status"].value_counts())

def drop(step, mask, reason):
    global orders
    n = len(orders)
    orders = orders[~mask]
    add_log(step, n, len(orders), n - len(orders), reason)

print(orders["amount"].quantile([0.5, 0.99, 0.999]))
print("max:", orders["amount"].max())

# 4. Tamlıq, düzgünlük, dəqiqlik
drop("boş_məbləğ", orders["amount"].isna(), "məbləğ yoxdur (N/A)")
drop("mənfi_məbləğ", orders["amount"] < 0, "satış məbləği mənfi ola bilməz")
drop("outlier_məbləğ", orders["amount"] > 1000, "adi məbləğlərdən qat-qat böyükdür")

# 5. Vaxtında olma
orders = orders.assign(order_date=pd.to_datetime(orders["order_date"], format="%d.%m.%Y"))
drop("gələcək_tarix", orders["order_date"] > "2026-12-31", "tarix 2026-cı ildən sonradır")
print("14.12.2026-dan sonrakı tarixlər:", int((orders["order_date"] > "2026-12-14").sum()))

# 6. Birləşdirmə
assert customers["customer_id"].is_unique, "müştəri cədvəlində təkrar id var"
n = len(orders)
merged = orders.merge(customers, on="customer_id", how="left",
                      validate="many_to_one", indicator=True)
missing = merged["_merge"] == "left_only"
merged["city"] = merged["city"].fillna("Naməlum")
add_log("müştərisi_tapılmayan", n, len(merged), int(missing.sum()),
        "silinmədi, şəhər Naməlum yazıldı")

done = merged["status"] == "completed"
total = merged.loc[done, "amount"].sum()
unknown = merged.loc[done & missing, "amount"].sum()
print(merged["_merge"].value_counts())
print(f"tamamlanmış gəlir: {total:.2f}, naməlum müştəri: {unknown:.2f} ({unknown / total * 100:.2f}%)")

# 7. Analitik cədvəllər
comp = merged[merged["status"] == "completed"]
comp = comp.assign(month=comp["order_date"].dt.month)
pivot = comp.pivot_table(index="city", columns="month", values="amount",
                         aggfunc="sum", fill_value=0).round(2)
pivot.to_csv("pivot_city_month.csv", encoding="utf-8")
print(pivot.T.to_string())

s = merged.sort_values(["customer_id", "order_date", "order_id"])
s = s.assign(nr=s.groupby("customer_id").cumcount())
first = s[s["nr"] == 0].set_index("customer_id")["order_date"]
second = s[s["nr"] == 1].set_index("customer_id")["order_date"]
gap = (second - first).dropna().dt.days
print("1-ci və 2-ci sifariş arası median (gün):", gap.median())

by_month = comp.groupby("month")["amount"].sum()
by_city = comp[comp["city"] != "Naməlum"].groupby("city")["amount"].sum()
print(f"ən gəlirli ay: {by_month.idxmax()} ({by_month.max():.2f})")
print(f"ən gəlirli şəhər: {by_city.idxmax()} ({by_city.max():.2f})")
