"""Bukti untuk laporan: bandingkan GA dengan pencarian lengkap (brute force).
Jalankan: python uji_perbandingan.py"""
import itertools, time
from data_loader import muat_data, KATEGORI
from bobot import hitung_bobot
from ga import cari_terbaik, ke_records, fitness, _rakit

d = muat_data("data/komponen.xlsx")
bobot, keb = hitung_bobot(["Gaming"], "")
pref, budget = {"rgb": True}, 10_000_000
rec = ke_records(d)

UTAMA = [k for k in KATEGORI if k != "Pendingin"]
ruang = 1
for k in KATEGORI:
    ruang *= len(rec[k])
print(f"Ruang pencarian (semua gen): {ruang:,} kombinasi")

# Brute force: pendingin hanya dienumerasi jika CPU tidak punya pendingin bawaan
t = time.time(); terbaik = float("-inf"); diuji = 0
for kr in itertools.product(*[range(len(rec[k])) for k in UTAMA]):
    cpu = rec["CPU"][kr[UTAMA.index("CPU")]]
    pilihan_pendingin = [0] if cpu["Pendingin_Bawaan"] else range(len(rec["Pendingin"]))
    for c in pilihan_pendingin:
        terbaik = max(terbaik, fitness(_rakit(rec, list(kr) + [c]), bobot, keb, pref, budget))
        diuji += 1
print(f"Brute force : fitness {terbaik:.2f} | {time.time()-t:.1f} detik | {diuji:,} rakitan diperiksa")

t = time.time()
h = cari_terbaik(d, bobot, keb, pref, budget, seed=1)
print(f"GA (5 run)  : fitness {h['fitness']:.2f} | {time.time()-t:.2f} detik")

hasil = [cari_terbaik(d, bobot, keb, pref, budget, n_run=1, seed=s)["fitness"] for s in range(20)]
print(f"GA 1 run x20: min {min(hasil):.2f} | max {max(hasil):.2f} | rata-rata {sum(hasil)/len(hasil):.2f}")
