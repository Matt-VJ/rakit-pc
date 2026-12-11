"""Pembobotan kebutuhan (bobot kumulatif): tiap aturan 'if' berdiri sendiri."""
import re
import difflib

KOMPONEN_BOBOT = ["cpu", "gpu", "ram", "ssd"]

# kebutuhan -> (kata kunci, tambahan poin)
ATURAN = {
    "Coding":  (["coding", "program", "developer", "software", "ngoding"], {"cpu": 2, "ram": 2}),
    "Gaming":  (["game", "gaming", "gim", "3d", "bermain", "gamer"],                    {"gpu": 3, "ram": 1}),
    "Editing": (["edit", "video", "premiere", "render", "desain", "streaming"],
                {"cpu": 2, "gpu": 1, "ram": 2, "ssd": 1}),
    "Kantor":  (["kantor", "office", "word", "excel", "sekolah", "tugas", "kuliah"],
                {"cpu": 1, "ssd": 1}),
}
# aturan tambahan (bukan pilihan di menu): kata kunci penyimpanan menaikkan bobot SSD
ATURAN_TAMBAHAN = [
    (["penyimpan", "simpan", "storage", "ssd", "hdd", "arsip", "koleksi", "kapasitas"], {"ssd": 3}),
]
# kebutuhan -> kolom skor yang dipakai untuk CPU & VGA
KOLOM_SKOR = {
    "Gaming": ["Skor_Gaming"],
    "Editing": ["Skor_Editing"],
    "Coding": ["Skor_Editing", "Skor_Kantor"],
    "Kantor": ["Skor_Kantor"],
}
PILIHAN_KEBUTUHAN = list(ATURAN.keys())


def _cocok(teks, kata_kunci):
    kata = re.findall(r"[a-z0-9]+", teks.lower())
    for k in kata_kunci:
        for w in kata:
            if w.startswith(k):
                return True
            if len(w) >= 5 and difflib.get_close_matches(w, [k], n=1, cutoff=0.8):  # toleransi typo
                return True
    return False


def hitung_bobot(pilihan=None, teks=""):
    """Return (bobot_ternormalisasi, kebutuhan_terdeteksi:list)."""
    pilihan = set(pilihan or [])
    bobot = {k: 1 for k in KOMPONEN_BOBOT}          # bobot awal netral
    aktif = []
    for nama, (kata_kunci, tambahan) in ATURAN.items():
        if nama in pilihan or _cocok(teks, kata_kunci):   # blok if berdiri sendiri
            aktif.append(nama)
            for k, poin in tambahan.items():
                bobot[k] += poin
    for kata_kunci, tambahan in ATURAN_TAMBAHAN:
        if _cocok(teks, kata_kunci):
            for k, poin in tambahan.items():
                bobot[k] += poin
    if not aktif:
        aktif = ["Kantor"]                           # default jika tidak ada yang terdeteksi
    total = sum(bobot.values())
    return {k: v / total for k, v in bobot.items()}, aktif


def normalisasi(bobot):
    total = sum(bobot.values()) or 1
    return {k: v / total for k, v in bobot.items()}
