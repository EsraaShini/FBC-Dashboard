from pathlib import Path
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import adjusted_rand_score, davies_bouldin_score, silhouette_score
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

features = [
    "recency",
    "frequency",
    "total_sales",
    "total_profit",
    "avg_discount",
]
X_scaled = StandardScaler().fit_transform(cust_df[features])

# 2. تدريب K-Means و Agglomerative عند k=4
km_labels = KMeans(n_clusters=4, random_state=42, n_init=20).fit_predict(X_scaled)
agg_labels = AgglomerativeClustering(n_clusters=4, linkage="ward").fit_predict(
    X_scaled
)

# 3. مقارنة مؤشرات الجودة والتوافق بين النموذجين
metrics = pd.DataFrame([
    {
        "model": "KMeans (k=4)",
        "silhouette": round(silhouette_score(X_scaled, km_labels), 4),
        "davies_bouldin": round(davies_bouldin_score(X_scaled, km_labels), 4),
    },
    {
        "model": "Agglomerative Ward (k=4)",
        "silhouette": round(silhouette_score(X_scaled, agg_labels), 4),
        "davies_bouldin": round(davies_bouldin_score(X_scaled, agg_labels), 4),
    },
])

print("Model quality comparison:")
print(metrics.to_string(index=False))

ari = adjusted_rand_score(km_labels, agg_labels)
print(f"\nAdjusted Rand Index (agreement between models): {ari:.4f}")