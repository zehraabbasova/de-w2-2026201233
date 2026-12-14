import time
import pandas as pd
import polars as pl

ID = "2026201233"
ORDERS, CUSTOMERS = f"data/orders_{ID}.csv", f"data/customers_{ID}.jsonl"
CITY = {"bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
        "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
        "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
        "lənkəran": "Lənkəran", "lankaran": "Lənkəran"}

def run_pandas():
    o = pd.read_csv(ORDERS).drop_duplicates()
    c = pd.read_json(CUSTOMERS, lines=True).drop_duplicates()
    c["city"] = c["city"].str.strip().str.lower().map(CITY)
    o["status"] = o["status"].str.lower()
    o = o[o["amount"].notna() & (o["amount"] >= 0) & (o["amount"] <= 1000)].copy()
    o["order_date"] = pd.to_datetime(o["order_date"], format="%d.%m.%Y")
    o = o[o["order_date"] <= "2026-12-31"]
    m = o.merge(c, on="customer_id", how="left", validate="many_to_one")
    m["city"] = m["city"].fillna("Naməlum")
    m = m[m["status"] == "completed"]
    m = m.assign(month=m["order_date"].dt.month)
    return m.groupby(["city", "month"], as_index=False)["amount"].sum()

def polars_plan():
    o = (pl.scan_csv(ORDERS, null_values="N/A", schema_overrides={"amount": pl.Float64})
         .unique(maintain_order=True)
         .with_columns(pl.col("status").str.to_lowercase(),
                       pl.col("order_date").str.to_date("%d.%m.%Y"))
         .filter(pl.col("amount").is_between(0, 1000),
                 pl.col("order_date") <= pl.date(2026, 12, 31)))
    c = (pl.scan_ndjson(CUSTOMERS)
         .unique(maintain_order=True)
         .with_columns(pl.col("city").str.strip_chars().str.to_lowercase().replace_strict(CITY)))
    return (o.join(c, on="customer_id", how="left", validate="m:1")
            .with_columns(pl.col("city").fill_null("Naməlum"))
            .filter(pl.col("status") == "completed")
            .group_by("city", pl.col("order_date").dt.month().alias("month"))
            .agg(pl.col("amount").sum()))

def measure(fn):
    times = []
    for _ in range(3):
        start = time.perf_counter()
        result = fn()
        times.append(time.perf_counter() - start)
    return result, sum(times) / 3

a, t_pandas = measure(run_pandas)
b, t_polars = measure(lambda: polars_plan().collect().to_pandas())

both = a.merge(b, on=["city", "month"], how="outer", suffixes=("_pd", "_pl"))
diff = (both["amount_pd"] - both["amount_pl"]).abs()
same = bool(diff.notna().all() and diff.max() < 0.01)

plan = polars_plan().explain()
open("polars_explain.txt", "w", encoding="utf-8").write(plan)
print(plan)
print(f"qrup sayı: {len(a)} / {len(b)}, nəticələr eynidir: {same}")
print(f"cəm: pandas {a['amount'].sum():.2f}, polars {b['amount'].sum():.2f}")
print(f"pandas: {t_pandas:.3f} s, polars: {t_polars:.3f} s")
