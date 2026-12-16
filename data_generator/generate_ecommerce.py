import numpy as np
import pandas as pd
from datetime import datetime, timedelta

rng = np.random.default_rng(42)

N_CUSTOMERS = 3_000
N_PRODUCTS = 500
N_ORDERS = 80_000
START = datetime(2026, 1, 1)
DAYS = 330

# ---------- customers ----------
cities = ["Cairo", "Giza", "Alexandria", "Mansoura", "Assiut", "Luxor", "Aswan", "Tanta", "Port Said", "Suez"]
customers = pd.DataFrame({
    "customer_id": [f"C{i:05d}" for i in range(1, N_CUSTOMERS + 1)],
    "full_name": [f"Customer {i}" for i in range(1, N_CUSTOMERS + 1)],
    "email": [f"customer{i}@example.com" for i in range(1, N_CUSTOMERS + 1)],
    "phone": ["01" + str(rng.integers(10**8, 10**9 - 1)) for _ in range(N_CUSTOMERS)],
    "city": rng.choice(cities, N_CUSTOMERS),
    "segment": rng.choice(["New", "Regular", "VIP"], N_CUSTOMERS, p=[0.4, 0.5, 0.1]),
    "signup_date": [(START - timedelta(days=int(d))).date() for d in rng.integers(1, 1500, N_CUSTOMERS)],
})

# ---------- products ----------
categories = ["Electronics", "Fashion", "Home", "Beauty", "Sports", "Books", "Grocery"]
base_price = {"Electronics": 6.5, "Fashion": 5.2, "Home": 5.4, "Beauty": 4.4, "Sports": 5.0, "Books": 3.8, "Grocery": 3.4}
prod_cat = rng.choice(categories, N_PRODUCTS)
unit_price = np.array([np.round(rng.lognormal(base_price[c], 0.5), 2) for c in prod_cat])
products = pd.DataFrame({
    "product_id": [f"P{i:04d}" for i in range(1, N_PRODUCTS + 1)],
    "product_name": [f"Product {i}" for i in range(1, N_PRODUCTS + 1)],
    "category": prod_cat,
    "brand": rng.choice(["BrandA", "BrandB", "BrandC", "BrandD", "BrandE"], N_PRODUCTS),
    "unit_price": unit_price,
    "unit_cost": np.round(unit_price * rng.uniform(0.55, 0.8, N_PRODUCTS), 2),
})

# ---------- orders ----------
offsets = rng.integers(0, DAYS * 86400, N_ORDERS)
orders = pd.DataFrame({
    "order_id": [f"O{i:07d}" for i in range(1, N_ORDERS + 1)],
    "customer_id": rng.choice(customers["customer_id"], N_ORDERS),
    "order_timestamp": [START + timedelta(seconds=int(s)) for s in offsets],
    "status": rng.choice(["DELIVERED", "SHIPPED", "CANCELLED", "RETURNED"], N_ORDERS, p=[0.80, 0.05, 0.08, 0.07]),
    "payment_method": rng.choice(["CARD", "COD", "WALLET", "INSTALLMENT"], N_ORDERS, p=[0.4, 0.35, 0.15, 0.10]),
    "channel": rng.choice(["WEB", "MOBILE_APP"], N_ORDERS, p=[0.45, 0.55]),
    "shipping_city": rng.choice(cities, N_ORDERS),
})
orders = orders.sort_values("order_timestamp").reset_index(drop=True)

# ---------- order items ----------
items_per_order = rng.choice([1, 2, 3, 4], N_ORDERS, p=[0.5, 0.3, 0.15, 0.05])
order_ids = np.repeat(orders["order_id"].values, items_per_order)
n_items = len(order_ids)
prod_idx = rng.integers(0, N_PRODUCTS, n_items)
order_items = pd.DataFrame({
    "order_item_id": [f"OI{i:08d}" for i in range(1, n_items + 1)],
    "order_id": order_ids,
    "product_id": products["product_id"].values[prod_idx],
    "quantity": rng.choice([1, 2, 3], n_items, p=[0.7, 0.2, 0.1]),
    "unit_price": products["unit_price"].values[prod_idx],
    "discount_pct": rng.choice([0, 5, 10, 20], n_items, p=[0.6, 0.15, 0.15, 0.1]),
})
order_items["net_amount"] = np.round(
    order_items["quantity"] * order_items["unit_price"] * (1 - order_items["discount_pct"] / 100), 2)

# ---------- payments (one per order; must equal the sum of its items) ----------
order_totals = order_items.groupby("order_id")["net_amount"].sum().round(2)
payments = pd.DataFrame({
    "payment_id": [f"PAY{i:07d}" for i in range(1, N_ORDERS + 1)],
    "order_id": orders["order_id"],
    "amount": orders["order_id"].map(order_totals).values,
    "method": orders["payment_method"],
    "status": orders["status"].map({"DELIVERED": "PAID", "SHIPPED": "PAID", "RETURNED": "REFUNDED", "CANCELLED": "FAILED"}),
})
order_items = order_items.drop(columns=["net_amount"])

# ---------- inject dirty data on purpose ----------
dups = orders.sample(int(N_ORDERS * 0.01), random_state=1)
orders = pd.concat([orders, dups], ignore_index=True)
orders.loc[orders.sample(frac=0.015, random_state=2).index, "shipping_city"] = None
order_items.loc[order_items.sample(frac=0.005, random_state=3).index, "quantity"] *= -1
order_items.loc[order_items.sample(frac=0.003, random_state=4).index, "unit_price"] = 0
order_items.loc[order_items.sample(frac=0.002, random_state=5).index, "product_id"] = "P9999"
bad = payments.sample(frac=0.003, random_state=6).index
payments.loc[bad, "amount"] = (payments.loc[bad, "amount"] * 0.9).round(2)

orders = orders.sample(frac=1, random_state=7).reset_index(drop=True)

# ---------- save ----------
customers.to_csv("customers.csv", index=False)
products.to_csv("products.csv", index=False)
orders.to_csv("orders.csv", index=False)
order_items.to_csv("order_items.csv", index=False)
payments.to_csv("payments.csv", index=False)

print("customers:", len(customers))
print("products:", len(products))
print("orders:", len(orders), "(includes duplicates)")
print("order_items:", len(order_items))
print("payments:", len(payments))
