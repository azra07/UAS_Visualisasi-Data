# Dashboard Okupansi, Pendapatan, dan Profitabilitas Properti Kost (2019–2026*)

Proyek **Ujian Akhir Semester (UAS) — Analisis Data dan Visualisasi Informasi**  
**Penulis:** Putri Fatima Az'hara (`2410817120001`)  
**Dashboard Live:** https://dashboard-kost.streamlit.app/

---

## 1. Problem (Permasalahan)
Meskipun properti kost (26 kamar pada 3 blok) mencatat **1.700 transaksi** dengan estimasi okupansi stabil (**65,7%**), pembukuan manual membuat pengelola tidak menyadari terjadinya **erosi margin laba** akibat lonjakan biaya operasional bulanan (**+68,4%** sejak 2019) yang tidak diimbangi pengendalian utilitas maupun evaluasi performa kamar dan kapasitas antar blok.

## 2. Dataset & Script Pengolahan Data
- **`Dataset_Kost_Clean_Transform.csv`** — 1.700 transaksi penyewa (Januari 2019 – Juni 2026 / 90 bulan aktif), 34 variabel hasil pembersihan, rekayasa fitur, dan anonimisasi PII (`Nama → Penghuni_ID`).
- **`Dataset/Biaya operasional kost.xlsx`** — 90 bulan data biaya operasional (12 komponen pengeluaran: Listrik PLN, Air PDAM, Kebersihan, Perawatan, Wi-Fi, Servis AC, dll.).
- **`scripts/`** — Script Jupyter Notebook pengolahan & pembersihan data (`cleaning.ipynb`, `Cleaning_Perbaikan.ipynb`, `gabung1.ipynb`).
- **`Alur_Pengolahan_Data_VISDAT.drawio`** — Diagram alur (*flowchart*) pengolahan data dan visualisasi.

## 3. Tools
- **Python 3.13**, **Pandas**, **NumPy** — pembersihan data, anonimisasi PII, agregasi KPI
- **Streamlit** & **Plotly** — dashboard interaktif 5 tab dengan filter dinamis & 9 *inline insight cards* (berbasis persentase & indeks)
- **Draw.io** & **Canva** — diagram alur & poster A3 (*data storytelling*)
- **GitHub** & **Streamlit Community Cloud** — publikasi kode & deployment web

## 4. Dashboard Interaktif
Dashboard dapat diakses langsung di **https://dashboard-kost.streamlit.app/** dengan 5 KPI Cards, filter sidebar, 15 visualisasi interaktif, dan **9 Insight Cards dinamis** (seluruh metrik finansial disajikan dalam **persentase & indeks** tanpa nominal uang) pada 5 tab fokus:
1. **📈 Tren & Musiman** — Tren bulanan indeks pendapatan & transaksi, kontribusi tahunan (%), heatmap musiman *(Insight 1–2)*
2. **🛏️ Kamar & Fasilitas** — Kontribusi blok × AC (%), kontras AC vs Non-AC (%), indeks produktivitas ruang/m², pemetaan 26 kamar *(Insight 3–4)*
3. **🗺️ Demografi & Sewa** — Top 12 provinsi asal, sunburst wilayah & pulau, perbandingan tipe sewa (%) *(Insight 5–6)*
4. **🧩 Kapasitas Kamar** — Volume & proporsi (%) Optimal vs Under-capacity vs Overcapacity per blok *(Insight 7)*
5. **📊 Profitabilitas & Biaya** — Indeks pendapatan vs indeks biaya (2019=100) & margin laba (%), struktur 12 komponen biaya (%), tren margin vs rasio biaya bulanan (%) *(Insight 8–9)*

![Screenshot Dashboard Utama](assets/Screenshot_Dashboard_Utama.png)

## 5. Key Insights Utama
1. **Erosi Margin Laba (+68,4% Biaya Ops):** Indeks biaya operasional melonjak **+68,4%** (indeks 100 di 2019 → 168,4 di 2026*), menekan margin laba bersih dari **65,5% (2020)** turun ke **43,9% (2026*)**.
2. **Dominasi Nilai Kamar AC:** Hanya **38,5% unit (10 kamar AC)** menyumbang **60,0% total pendapatan**; 4 kamar AC Lantai 2 melampaui gabungan 10 kamar Non-AC Lantai 2.
3. **Beban Utilitas Listrik & Air (64,4%):** Listrik PLN (**45,8%**) dan Air PDAM (**18,6%**) menyedot hampir dua pertiga seluruh biaya operasional.
4. **Pasar Perantau (91,8%) & Sewa Bulanan (96,7%):** Mayoritas penyewa berasal dari luar Kalsel (**50,8%** Pulau Jawa), sewa bulanan menjadi tulang punggung pendapatan dengan **40,8%** *repeat tenants*.
5. **Ketimpangan Kapasitas Kamar:** **99,5%** Blok Bawah (kapasitas 3 orang) *under-capacity*, sementara **99,2%** kasus *overcapacity* menumpuk di Lantai 2 & Rumah Sebelah.

## 6. Recommendation (Rekomendasi Prioritas)
- **Kendali Utilitas:** Terapkan **token listrik prabayar per kamar AC** dan jadwalkan servis AC rutin setiap 3 bulan.
- **Optimasi Kamar & Kapasitas:** Konversi bertahap kamar Non-AC terlaris menjadi AC, buka paket *sharing room* resmi di Blok Bawah, dan tegakkan Biaya Tambah Penghuni pada kasus *overcapacity*.
- **Pemasaran & Digitalisasi:** Gencarkan promosi digital untuk perantau luar Kalsel (paket sewa 3–6 bulan) dan digitalisasi formulir check-in wajib identitas (mengatasi 43,6% transaksi mentah tanpa NIK).

## 7. Poster A3 (Data Story)
![Poster A3 UAS VISDAT](assets/Poster_A3_UAS_VISDAT.png)

## Cara Menjalankan Secara Lokal
```bash
pip install -r requirements.txt
streamlit run App.py
```
