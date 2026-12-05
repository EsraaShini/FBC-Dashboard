from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# 1. تحميل البيانات وتجهيز المجموعات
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
cust_df["cluster"] = KMeans(n_clusters=4, random_state=42, n_init=20).fit_predict(
    X_scaled
)

# 2. حساب الانحراف النسبي (%) عن المتوسط العام لكل متغير
overall_mean = cust_df[features].mean()
cluster_mean = cust_df.groupby("cluster")[features].mean()
rel_diff_pct = ((cluster_mean - overall_mean) / overall_mean) * 100

# 3. رسم المخطط وحفظه
ax = rel_diff_pct.T.plot(kind="bar", figsize=(10, 5), width=0.75)
ax.axhline(0, color="black", linewidth=1)
ax.set_title("Cluster Profiles (% Deviation from Overall Mean)", fontsize=12)
ax.set_xlabel("Features", fontsize=10)
ax.set_ylabel("Deviation from Mean (%)", fontsize=10)
ax.tick_params(axis="x", rotation=20)
ax.legend(title="Cluster", labels=["C0", "C1", "C2", "C3"])
ax.grid(True, axis="y", alpha=0.3)

plt.tight_layout()
chart_path = base_dir / "clusters_comparison.png"
plt.savefig(chart_path, dpi=150)
print("Saved chart to:", chart_path)