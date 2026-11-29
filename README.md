# 📊 NusantaraCart Analytics — Executive Revenue & Logistics SLA Dashboard

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.38+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-Analytical_SQL-FFF000?style=for-the-badge&logo=duckdb&logoColor=black)
![Plotly](https://img.shields.io/badge/Plotly-Interactive_BI-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)

> 🔗 **Live Interactive Demo:** [https://nusantaracart.streamlit.app](https://nusantaracart.streamlit.app)

---

## 🎯 Ringkasan Bisnis (Business Context)

Dalam operasional *e-commerce*, perbedaan definisi metrik antar divisi sering memicu keputusan yang tidak sinkron:
* **Tim Commercial** berfokus pada pertumbuhan pendapatan kotor (*GMV*) dan nilai rata-rata pesanan (*AOV*).
* **Tim Finance** berfokus pada profitabilitas bersih (*Net Profit*) setelah memperhitungkan harga pokok penjualan (*COGS*) dan subsidi ongkos kirim.
* **Tim Operations** berfokus pada ketepatan waktu pengiriman (*On-Time Delivery SLA*) dan evaluasi kinerja vendor kurir.

**NusantaraCart Analytics** dirancang sebagai portal analitik terpusat (*Single Source of Truth*) yang menyatukan ketiga sudut pandang tersebut ke dalam satu dasbor interaktif. Aplikasi ini menggantikan distribusi file *spreadsheet* statis dengan kueri SQL terstandardisasi, visualisasi dinamis, serta fitur ekspor laporan siap audit dalam format Microsoft Excel (`.xlsx`).

---

## 🖼️ Pratinjau Dasbor

| Ringkasan Eksekutif & Keuangan | Analisis SLA Logistik (Heatmap) |
| :---: | :---: |
| ![Executive Overview](assets/01-executive-overview.png) | ![Logistics Heatmap](assets/02-logistics-heatmap.png) |

**Transparansi Kueri SQL & Ekspor Excel Lintas Divisi:**
![SQL Audit & Excel Export](assets/03-sql-audit-excel.png)

---

## 🏗️ Arsitektur Sistem & Tech Stack

Aplikasi memisahkan lapisan penyimpanan analitik, logika perhitungan metrik, dan antarmuka pengguna agar mudah dikelola serta siap dijalankan di berbagai lingkungan server:

```mermaid
flowchart LR
    A[generate_data.py<br/>5.000 Transaksi Simulasi] --> B[(DuckDB<br/>fact_orders)]
    B --> C[Analytical SQL Layer<br/>CTE & Kalkulasi SLA]
    C --> D[Streamlit & Plotly UI<br/>Filter Lintas Dimensi]
    D --> E[Eksekutif / Tim Bisnis<br/>Web Browser & Ekspor .xlsx]
    subgraph Containerized Deployment
    B
    C
    D
    end
```

| Komponen | Teknologi | Peran dalam Sistem |
| :--- | :--- | :--- |
| **Analytical Database** | **DuckDB** | Menjalankan kueri SQL analitik (*CTE*, agregasi kondisional) langsung di atas file database lokal dengan latensi rendah. |
| **Data Processing** | **Python (Pandas, NumPy)** | Membangkitkan dataset transaksi e-commerce yang realistis, transformasi tabel, dan rekayasa fitur (*feature engineering*). |
| **BI & Visualisasi** | **Streamlit & Plotly** | Menyediakan antarmuka web interaktif multi-tab, kontrol filter serentak, serta grafik *hover/zoom* responsif. |
| **Kolaborasi Bisnis** | **OpenPyXL** | Mengonversi hasil irisan data terfilter menjadi file `.xlsx` siap pakai untuk kebutuhan simulasi tim Finance dan Operations. |
| **Deployment** | **Docker & Docker Compose** | Membungkus seluruh dependensi dan konfigurasi *non-root* ke dalam kontainer terisolasi agar siap produksi. |

---

## ✨ Fitur Utama

1. **Ringkasan Eksekutif & Keuangan:**
   * Kartu KPI *real-time* untuk **Total GMV**, **Net Profit & Margin (%)**, **SLA Ketepatan Kirim (%)**, dan **Average Order Value (AOV)**.
   * Grafik tren bulanan perbandingan *GMV vs. Net Profit* serta peringkat kontribusi profit per kategori produk.
2. **Performa Logistik & SLA Kurir:**
   * Perbandingan tingkat ketepatan pengiriman antar mitra logistik (JNE Express, J&T Express, SiCepat, AnterAja).
   * **Heatmap SLA (Kota × Kurir)** untuk mendeteksi hambatan rute pengiriman regional secara visual.
3. **Audit Kueri SQL & Ekspor Excel:**
   * Menampilkan kueri SQL (*Common Table Expression*) yang dieksekusi di balik layar demi transparansi rumus bisnis antar divisi.
   * Tombol unduh satu klik untuk mengekspor hasil filter ke format `.xlsx`.

---

## 💡 Contoh Temuan Analitis (Key Insights)

Berdasarkan analisis terhadap 5.000 transaksi pada dataset simulasi:
* **Identifikasi Bottleneck Rute Luar Jawa:** *Heatmap SLA* secara langsung menyoroti penurunan tingkat ketepatan pengiriman pada rute **Medan** dan **Makassar** untuk vendor kurir tertentu dibandingkan rata-rata nasional.
* **Rekomendasi Bisnis:** Tim Operations dapat mengalihkan alokasi pengiriman rute luar Jawa ke vendor dengan skor SLA tertinggi pada kota tujuan tersebut guna menekan tingkat keterlambatan paket tanpa menaikkan biaya logistik secara signifikan.

---

## 📁 Struktur Direktori

```text
nusantaracart-analytics/
├── data/
│   ├── nusantaracart.duckdb         # Database analitik DuckDB (otomatis dibuat saat build)
│   └── sampel_laporan_divisi.xlsx   # Sampel laporan Excel lintas divisi
├── app.py                           # Aplikasi utama Streamlit & visualisasi Plotly
├── generate_data.py                 # Generator dataset simulasi & inisialisasi tabel SQL
├── requirements.txt                 # Daftar pustaka Python
├── Dockerfile                       # Konfigurasi image Docker standar produksi
├── docker-compose.yml               # Orkestrasi layanan kontainer
├── .dockerignore                    # Pengecualian file lokal saat build Docker
└── README.md                        # Dokumentasi proyek
```

---

## 🚀 Panduan Menjalankan Aplikasi

### Opsi 1: Menggunakan Docker Compose (Direkomendasikan)

Pastikan Docker sudah terpasang, lalu jalankan perintah berikut di direktori utama proyek:

```bash
git clone [https://github.com/fjrngrh/nusantaracart-analytics.git](https://github.com/fjrngrh/nusantaracart-analytics.git)
cd nusantaracart-analytics
docker compose up -d --build
```

Buka *browser* dan akses **`http://localhost:8501`**. Untuk menghentikan layanan:

```bash
docker compose down
```

### Opsi 2: Menggunakan Docker CLI Standar

```bash
docker build -t nusantaracart-analytics:1.0 .
docker run -d --name nusantaracart-app -p 8501:8501 nusantaracart-analytics:1.0
```

### Opsi 3: Menjalankan Secara Lokal (Python Virtual Environment)

```bash
git clone [https://github.com/fjrngrh/nusantaracart-analytics.git](https://github.com/fjrngrh/nusantaracart-analytics.git)
cd nusantaracart-analytics

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python generate_data.py
streamlit run app.py
```

---

## 👤 Kontak & Portofolio

Dikembangkan oleh **Ahmad Fajar Nugraha** sebagai studi kasus implementasi *Modern Data Analytics & Cross-Functional BI*.

* **GitHub:** [github.com/fjrngrh](https://github.com/fjrngrh)
* **LinkedIn:** [linkedin.com/in/ahmad-fajar-nugraha-b86461228]([https://www.linkedin.com/in/username-linkedin-kamu)](https://www.linkedin.com/in/ahmad-fajar-nugraha-b86461228)
* **Email:** fajarnugraha29@gmail.com
* **Live Dashboard:** [nusantaracart.streamlit.app](https://nusantaracart.streamlit.app)
