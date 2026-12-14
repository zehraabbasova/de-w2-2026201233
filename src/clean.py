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
