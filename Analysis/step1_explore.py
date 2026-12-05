from pathlib import Path
import pandas as pd

# تحديد مسار المجلد الذي يوجد به هذا الملف البرمجي تحديداً
base_dir = Path(__file__).resolve().parent
csv_path = base_dir / "SuperStoreOrders - SuperStoreOrders.csv"

print("Resolved CSV path:", csv_path)
print("File exists?:", csv_path.exists())

df = pd.read_csv(csv_path)
print("Loaded shape:", df.shape)