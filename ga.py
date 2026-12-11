"""Genetic Algorithm untuk memilih rakitan PC.
Kromosom = list indeks komponen, satu gen per kategori (urutan data_loader.KATEGORI)."""
import random
from data_loader import KATEGORI
from bobot import KOLOM_SKOR
from kompatibilitas import cek, jumlah_pelanggaran, perlu_pendingin, pendingin_cocok

SKOR_TIPE_STORAGE = {"SSD NVME": 10, "SSD SATA": 7, "HDD": 3}
KAPASITAS_STORAGE_MAKS = 2000.0     # kapasitas (GB) yang dianggap skor penuh
PENALTI_BUDGET_TETAP = 60.0         # penalti begitu melebihi budget
PENALTI_BUDGET_RASIO = 200.0        # tambahan penalti sebanding dengan besar kelebihan
PENALTI_ATURAN = 100.0              # penalti per aturan kompatibilitas yang dilanggar


# ---------- skor komponen (0-10) ----------
def _skor_kolom(baris, kebutuhan):
    kol = [c for k in kebutuhan for c in KOLOM_SKOR[k]]
    return sum(float(baris[c]) for c in kol) / len(kol)


def skor_ram(b):
    return min(float(b["Kapasitas_GB"]) / 32.0, 1.0) * 10


def skor_storage(b):
    tipe = SKOR_TIPE_STORAGE.get(str(b["Tipe"]).upper(), 5)
    kap = min(float(b["Kapasitas_GB"]) / KAPASITAS_STORAGE_MAKS, 1.0) * 10
    return 0.5 * tipe + 0.5 * kap


def skor_dasar(rakitan, bobot, kebutuhan):
    """Skor kebutuhan 0-100 berdasarkan bobot cpu/gpu/ram/ssd."""
    s = (bobot["cpu"] * _skor_kolom(rakitan["CPU"], kebutuhan)
         + bobot["gpu"] * _skor_kolom(rakitan["VGA"], kebutuhan)
         + bobot["ram"] * skor_ram(rakitan["RAM"])
         + bobot["ssd"] * skor_storage(rakitan["Storage"]))
    return s * 10


def bonus_preferensi(rakitan, pref):
    b = 0.0
    if pref.get("rgb"):
        kat = ["Motherboard", "RAM", "VGA", "Casing"] + (["Pendingin"] if perlu_pendingin(rakitan) else [])
        b += 12.0 * sum(1 for k in kat if rakitan[k]["RGB"]) / len(kat)
    if pref.get("wifi") and rakitan["Motherboard"]["WiFi"]:
        b += 5.0
    w = pref.get("warna") or []                     # daftar warna yang dicentang
    if isinstance(w, str):
        w = [] if w == "Bebas" else [w]
    if w and str(rakitan["Casing"]["Warna"]).lower() in [x.lower() for x in w]:
        b += 5.0
    return b


def total_harga(rakitan):
    """Total harga. Pendingin hanya dihitung jika CPU tidak menyertakan pendingin bawaan."""
    total = 0.0
    for k in KATEGORI:
        if k == "Pendingin" and not perlu_pendingin(rakitan):
            continue
        total += float(rakitan[k]["Harga"])
    return total


def fitness(rakitan, bobot, kebutuhan, pref, budget):
    f = skor_dasar(rakitan, bobot, kebutuhan) + bonus_preferensi(rakitan, pref)
    total = total_harga(rakitan)
    if total > budget:                                   # penalti budget
        f -= PENALTI_BUDGET_TETAP + PENALTI_BUDGET_RASIO * (total - budget) / budget
    f -= PENALTI_ATURAN * jumlah_pelanggaran(rakitan)             # penalti kompatibilitas
    f -= 3.0 * total / budget                            # sedikit dorongan ke harga lebih murah
    return f


# ---------- operator GA ----------
def _rakit(rec, kromosom):
    return {k: rec[k][g] for k, g in zip(KATEGORI, kromosom)}


def ke_records(df_map):
    """DataFrame -> list of dict (jauh lebih cepat untuk evaluasi berulang)."""
    return {k: df_map[k].to_dict("records") for k in KATEGORI}


def _acak(df_map, kunci, rng):
    return [kunci[k] if k in kunci else rng.randrange(len(df_map[k])) for k in KATEGORI]


def jalankan_ga(df_map, bobot, kebutuhan, pref, budget, kunci=None,
                ukuran_populasi=50, generasi=100, p_crossover=0.8, p_mutasi=0.15,
                elitism=2, sabar=40, seed=None):
    """df_map: {kategori: DataFrame}; kunci: {kategori: index baris yang dikunci}.
    Return (kromosom_terbaik, fitness, riwayat_fitness_terbaik)."""
    rng = random.Random(seed)
    kunci = kunci or {}
    pop = [_acak(df_map, kunci, rng) for _ in range(ukuran_populasi)]

    def nilai(kr):
        return fitness(_rakit(df_map, kr), bobot, kebutuhan, pref, budget)

    def turnamen(skor, k=3):
        cand = rng.sample(range(len(pop)), min(k, len(pop)))
        return pop[max(cand, key=lambda i: skor[i])]

    riwayat, terbaik, f_terbaik, tanpa_naik = [], None, float("-inf"), 0
    for _ in range(generasi):
        skor = [nilai(kr) for kr in pop]
        urut = sorted(range(len(pop)), key=lambda i: skor[i], reverse=True)
        if skor[urut[0]] > f_terbaik + 1e-9:
            f_terbaik, terbaik, tanpa_naik = skor[urut[0]], list(pop[urut[0]]), 0
        else:
            tanpa_naik += 1
        riwayat.append(f_terbaik)
        if tanpa_naik >= sabar:
            break
        baru = [list(pop[i]) for i in urut[:elitism]]    # elitism
        while len(baru) < ukuran_populasi:
            a, b = turnamen(skor), turnamen(skor)
            if rng.random() < p_crossover:               # crossover seragam
                anak = [a[i] if rng.random() < 0.5 else b[i] for i in range(len(KATEGORI))]
            else:
                anak = list(a)
            for i, k in enumerate(KATEGORI):             # mutasi (gen terkunci tidak berubah)
                if k not in kunci and rng.random() < p_mutasi:
                    anak[i] = rng.randrange(len(df_map[k]))
            baru.append(anak)
        pop = baru
    return terbaik, f_terbaik, riwayat


def _valid(rakitan, budget):
    return total_harga(rakitan) <= budget and jumlah_pelanggaran(rakitan) == 0


def cari_terbaik(df_map, bobot, kebutuhan, pref, budget, kunci=None, n_run=5, seed=None,
                 maks_ulang=2, **param):
    """Jalankan GA beberapa kali (karena acak) dan ambil yang terbaik.
    Jika rakitan terbaik belum valid (melebihi budget / tidak kompatibel), GA diulang
    sampai maks_ulang kali. Jika tetap tidak valid, hasil dikembalikan apa adanya
    (aplikasi menampilkan peringatan)."""
    rec = ke_records(df_map)
    terbaik, putaran = None, 0
    for putaran in range(maks_ulang + 1):
        for i in range(n_run):
            s = None if seed is None else seed + putaran * 1000 + i
            kr, f, riw = jalankan_ga(rec, bobot, kebutuhan, pref, budget, kunci, seed=s, **param)
            if terbaik is None or f > terbaik[1]:
                terbaik = (kr, f, riw)
        if _valid(_rakit(rec, terbaik[0]), budget):
            break
    kr, f, riw = terbaik
    rakitan = _rakit(rec, kr)
    return {"rakitan": rakitan, "fitness": f, "riwayat": riw,
            "total": total_harga(rakitan), "sisa": budget - total_harga(rakitan),
            "status": cek(rakitan), "skor": skor_dasar(rakitan, bobot, kebutuhan),
            "bonus": bonus_preferensi(rakitan, pref), "pengulangan": putaran}


# ---------- saran tambahan ----------
def saran_upgrade(df_map, hasil, bobot, kebutuhan, pref, budget, kunci=None):
    df_map = ke_records(df_map)
    """Cari 1 penggantian komponen (CPU/VGA/RAM/Storage) yang menaikkan skor dan masih muat sisa budget."""
    rakitan = hasil["rakitan"]
    dasar = skor_dasar(rakitan, bobot, kebutuhan) + bonus_preferensi(rakitan, pref)
    terbaik = None
    kunci = set(kunci or [])                      # komponen yang dikunci pengguna tidak disarankan untuk diganti
    for kat in ["CPU", "VGA", "RAM", "Storage"]:
        if kat in kunci:
            continue
        for row in df_map[kat]:
            if row["Nama"] == rakitan[kat]["Nama"]:
                continue
            baru = dict(rakitan); baru[kat] = row
            if kat == "CPU" and perlu_pendingin(baru):          # CPU baru butuh pendingin: pilih termurah yang cocok
                cocok = [p for p in df_map["Pendingin"] if pendingin_cocok(row, p)]
                if not cocok:
                    continue
                baru["Pendingin"] = min(cocok, key=lambda p: p["Harga"])
            if total_harga(baru) > budget or jumlah_pelanggaran(baru) > 0:
                continue
            gain = skor_dasar(baru, bobot, kebutuhan) + bonus_preferensi(baru, pref) - dasar
            if gain > 0.5 and (terbaik is None or gain > terbaik[0]):
                terbaik = (gain, kat, rakitan[kat]["Nama"], row["Nama"], total_harga(baru) - hasil["total"])
    if terbaik is None:
        return None
    gain, kat, lama, baru, selisih = terbaik
    return f"Dengan sisa budget, ganti {kat} dari '{lama}' ke '{baru}' (tambah Rp{format(selisih, ",.0f").replace(",", ".")}) menaikkan skor sekitar {gain:.1f} poin."
