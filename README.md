# Asisten Rakit PC

Aplikasi web (Python + Streamlit) yang merekomendasikan rakitan PC dari kebutuhan dan budget,
memakai **Genetic Algorithm**. Data produk toko dibaca dari file Excel (`data/komponen.xlsx`).

## Menjalankan
```bash
python -m venv venv
venv\Scripts\activate            # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python buat_template.py          # hanya jika data/komponen.xlsx belum ada
streamlit run app.py
```

## Struktur
| File | Fungsi |
|---|---|
| `app.py` | Tampilan Streamlit (mode Awam/Paham, kunci komponen, preferensi, grafik) |
| `ga.py` | Genetic Algorithm, fungsi fitness, saran upgrade |
| `kompatibilitas.py` | Aturan socket, tipe RAM, daya PSU, ukuran casing, output layar, pendingin |
| `bobot.py` | Bobot kebutuhan kumulatif (pilihan + kata kunci) |
| `data_loader.py` | Membaca dan memvalidasi Excel |
| `buat_template.py` | Membuat template Excel berisi data CONTOH |
| `uji_perbandingan.py` | GA vs brute force (bahan laporan) |
| `data/komponen.xlsx` | Data toko (ganti dengan data asli) |

## Mengubah data toko
Edit `data/komponen.xlsx`: satu baris = satu produk yang dijual. Hapus baris produk yang tidak dijual lagi.
Jangan mengubah nama sheet dan nama kolom. Baca sheet **Panduan** di dalam file Excel.
Data bawaan hanyalah CONTOH (harga dan skor bukan data resmi).

## Deploy (Streamlit Community Cloud)
1. Unggah folder ini ke repository GitHub (publik).
2. Buka share.streamlit.io, login GitHub, **New app**, pilih repository dan file `app.py`.

## Pendingin otomatis
Sheet CPU punya kolom `Pendingin_Bawaan` (Ya/Tidak). Jika CPU terpilih tidak menyertakan pendingin,
sistem otomatis memilihkan pendingin dari sheet **Pendingin** (socket didukung, kemampuan menahan panas
minimal 120% TDP CPU) dan harganya masuk ke total. Jika CPU sudah menyertakan pendingin, pendingin tidak dihitung.
Keterbatasan: tinggi pendingin terhadap casing belum dicek.
