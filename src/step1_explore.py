import sys
import pandas as pd

ID = "2026201233"
orders = pd.read_csv(f"data/orders_{ID}.csv")
customers = pd.read_json(f"data/customers_{ID}.jsonl", lines=True)

def show(name, df, col):
    print(f"===== {name} =====")
    print("shape:", df.shape)
    df.info()
    print(df.isna().sum())
    print("tam dublikat:", df.duplicated().sum())
    print(df[col].value_counts())

if sys.argv[1] == "orders":
    show("ORDERS", orders, "status")
    print(orders.sample(8, random_state=1))
else:
    show("CUSTOMERS", customers, "city")
    print("tekrar customer_id:", customers["customer_id"].duplicated().sum())
