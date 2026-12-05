from pathlib import Path
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

# 1. تحميل البيانات وتجهيز جدول العملاء
base_dir = Path(__file__).resolve().parent
csv_path = base_dir / "SuperStoreOrders - SuperStoreOrders.csv"

df = pd.read_csv(csv_path)
df["sales_clean"] = pd.to_numeric(
    df["sales"].astype(str).str.replace(",", "", regex=False), errors="coerce"
)
df["order_date_dt"] = pd.to_datetime(
    df["order_date"], format="mixed", dayfirst=True, errors="coerce"
)

ref_date = df["order_date_dt"].max() + pd.Timedelta(days=1)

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

# 2. تحديد المتغيرات وتوحيد المقياس (Standardization)
features = [
    "recency",
    "frequency",
    "total_sales",
    "total_profit",
    "avg_discount",
]
scaler = StandardScaler()
X_scaled = scaler.fit_transform(cust_df[features])

# 3. اختبار قيم k من 2 إلى 8
results = []
for k in range(2, 9):
  km = KMeans(n_clusters=k, random_state=42, n_init=20)
  labels = km.fit_predict(X_scaled)
  results.append({
      "k": k,
      "inertia": round(km.inertia_, 2),
      "silhouette": round(silhouette_score(X_scaled, labels), 4),
  })

results_df = pd.DataFrame(results)
print(results_df.to_string(index=False))