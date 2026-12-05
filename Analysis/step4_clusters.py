from pathlib import Path
import pandas as pd
from sklearn.cluster import KMeans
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

# 2. توحيد المقياس وتطبيق K-Means عند k=4
features = [
    "recency",
    "frequency",
    "total_sales",
    "total_profit",
    "avg_discount",
]
scaler = StandardScaler()
X_scaled = scaler.fit_transform(cust_df[features])

kmeans = KMeans(n_clusters=4, random_state=42, n_init=20)
cust_df["cluster"] = kmeans.fit_predict(X_scaled)

# 3. استخراج خصائص كل مجموعة
cluster_summary = (
    cust_df.groupby("cluster")
    .agg(
        customers_count=("customer_name", "count"),
        pct_share=("customer_name", lambda x: len(x) / len(cust_df) * 100),
        recency_mean=("recency", "mean"),
        frequency_mean=("frequency", "mean"),
        total_sales_mean=("total_sales", "mean"),
        total_profit_mean=("total_profit", "mean"),
        avg_discount_mean=("avg_discount", "mean"),
    )
    .round(2)
)

print("Cluster profiles:")
print(cluster_summary.to_string())

# 4. حفظ النتائج في ملف CSV للاستفادة منها لاحقاً
output_path = base_dir / "customers_clustered_k4.csv"
cust_df.to_csv(output_path, index=False)
print("\nSaved clustered data to:", output_path)