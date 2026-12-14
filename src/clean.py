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
