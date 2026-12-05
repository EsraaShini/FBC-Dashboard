from pathlib import Path
import numpy as np
import pandas as pd

# 1. تحميل الملف وتنظيف المبيعات والتواريخ
base_dir = Path(__file__).resolve().parent
csv_path = base_dir / "SuperStoreOrders - SuperStoreOrders.csv"

df = pd.read_csv(csv_path)
df["sales_clean"] = pd.to_numeric(
    df["sales"].astype(str).str.replace(",", "", regex=False), errors="coerce"
)
df["order_date_dt"] = pd.to_datetime(
    df["order_date"], format="mixed", dayfirst=True, errors="coerce"
)

# 2. تحديد تاريخ مرجعي بعد آخر طلب بيوم واحد
ref_date = df["order_date_dt"].max() + pd.Timedelta(days=1)

# 3. تجميع البيانات لكل عميل
cust_df = (
    df.groupby("customer_name")
    .agg(
        recency=("order_date_dt", lambda x: (ref_date - x.max()).days),
        frequency=("order_id", "nunique"),
        total_sales=("sales_clean", "sum"),
        total_profit=("profit", "sum"),
        avg_discount=("discount", "mean"),
    )
    .reset_index()
)

# 4. فحص النتيجة والإحصاءات الوصفية
print("Customers table shape:", cust_df.shape)
print("\nFirst 5 customers:")
print(cust_df.head(5))
print("\nSummary statistics:")
print(cust_df.describe().T[["count", "mean", "std", "min", "50%", "max"]].round(2))