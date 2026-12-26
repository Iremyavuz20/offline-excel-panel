"""Create a small synthetic Turkish sales file for testing.

Owner of the full test datasets: Fatmanur Durak.
All names and values are random and fake. Never commit real personal data.

Run:  python data/samples/generate_sample.py
"""

import random
from pathlib import Path

import pandas as pd

random.seed(42)
CITIES = ["İstanbul", "Ankara", "İzmir", "Bursa", "Şanlıurfa", "Çanakkale"]
CATEGORIES = ["Kırtasiye", "Gıda", "Elektronik", "Giyim"]

rows = []
for i in range(1, 501):
    rows.append({
        "fatura_no": f"F{i:05d}",
        "tarih": pd.Timestamp("2026-01-01") + pd.Timedelta(days=random.randint(0, 364)),
        "şehir": random.choice(CITIES),
        "kategori": random.choice(CATEGORIES),
        "tutar_tl": round(random.uniform(50, 5000), 2),
    })

df = pd.DataFrame(rows)
df.loc[10, "tutar_tl"] = None                  # missing value
df.loc[20, "tutar_tl"] = 250000.0              # outlier
df = pd.concat([df, df.iloc[[5]]], ignore_index=True)  # duplicate row

out = Path(__file__).parent
df.to_csv(out / "sample_sales.csv", index=False, encoding="utf-8-sig")
df.to_excel(out / "sample_sales.xlsx", index=False)
print(f"Wrote {len(df)} rows to {out}")
