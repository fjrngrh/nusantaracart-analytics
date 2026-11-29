import os
import duckdb
import numpy as np
import pandas as pd

def build_database():
    os.makedirs("data", exist_ok=True)
    np.random.seed(2026)
    n_rows = 5000

    dates = pd.date_range(start="2026-01-01", end="2026-11-28", periods=n_rows)
    cities = np.random.choice(
        ["Jakarta", "Surabaya", "Bandung", "Medan", "Makassar", "Semarang"],
        size=n_rows,
        p=[0.32, 0.20, 0.18, 0.12, 0.10, 0.08]
    )
    categories = np.random.choice(
        ["Elektronik", "Fashion & Aksesoris", "Kesehatan & Kecantikan", "Rumah Tangga"],
        size=n_rows,
        p=[0.28, 0.30, 0.24, 0.18]
    )
    couriers = np.random.choice(
        ["JNE Express", "J&T Express", "SiCepat", "AnterAja"],
        size=n_rows,
        p=[0.30, 0.30, 0.25, 0.15]
    )

    # Simulasi harga berdasarkan kategori produk
    base_price_map = {
        "Elektronik": (450_000, 4_500_000),
        "Fashion & Aksesoris": (90_000, 650_000),
        "Kesehatan & Kecantikan": (75_000, 500_000),
        "Rumah Tangga": (120_000, 1_200_000),
    }

    revenues = []
    cogs_list = []
    for cat in categories:
        low, high = base_price_map[cat]
        rev = np.random.randint(low, high)
        margin_rate = np.random.uniform(0.18, 0.42)
        revenues.append(rev)
        cogs_list.append(int(rev * (1 - margin_rate)))

    # Simulasi SLA pengiriman (hari)
    target_days = np.where(np.isin(cities, ["Jakarta", "Bandung"]), 2, 4)
    delay_noise = np.random.choice([-1, 0, 0, 0, 1, 2, 3], size=n_rows, p=[0.15, 0.45, 0.15, 0.08, 0.09, 0.05, 0.03])
    # Tambahkan penalti keterlambatan khusus untuk rute luar Jawa pada kurir tertentu
    extra_delay = np.where((np.isin(cities, ["Medan", "Makassar"])) & (couriers == "AnterAja"), 2, 0)
    actual_days = np.maximum(1, target_days + delay_noise + extra_delay)

    df = pd.DataFrame({
        "order_id": [f"ORD-2026-{i:05d}" for i in range(1, n_rows + 1)],
        "order_date": dates,
        "customer_id": [f"CUST-{np.random.randint(1000, 2800)}" for _ in range(n_rows)],
        "city": cities,
        "category": categories,
        "courier": couriers,
        "revenue": revenues,
        "cogs": cogs_list,
        "shipping_cost": np.random.randint(12_000, 45_000, size=n_rows),
        "target_days": target_days,
        "actual_days": actual_days
    })

    # Simpan ke database DuckDB
    db_path = "data/nusantaracart.duckdb"
    con = duckdb.connect(db_path)
    con.execute("CREATE OR REPLACE TABLE fact_orders AS SELECT * FROM df")
    con.close()

    # Simpan sampel Excel untuk simulasi kolaborasi lintas divisi
    df.head(200).to_excel("data/sampel_laporan_divisi.xlsx", index=False)
    print(f"Database berhasil dibuat di {db_path} ({len(df)} baris transaksi).")

if __name__ == "__main__":
    build_database()
