"""Membaca & memvalidasi file Excel data toko."""
import pandas as pd

KATEGORI = ["CPU", "Motherboard", "RAM", "VGA", "Storage", "PSU", "Casing", "Pendingin"]

# kolom wajib per sheet
KOLOM_WAJIB = {
    "CPU": ["Nama", "Harga", "Socket", "TDP", "iGPU", "Skor_Gaming", "Skor_Editing", "Skor_Kantor", "Pendingin_Bawaan"],
    "Motherboard": ["Nama", "Harga", "Socket", "Tipe_RAM", "Ukuran", "RGB", "WiFi"],
    "RAM": ["Nama", "Harga", "Tipe_RAM", "Kapasitas_GB", "RGB"],
    "VGA": ["Nama", "Harga", "Dedicated", "TDP", "Skor_Gaming", "Skor_Editing", "Skor_Kantor", "RGB"],
    "Storage": ["Nama", "Harga", "Tipe", "Kapasitas_GB"],
    "PSU": ["Nama", "Harga", "Watt"],
    "Casing": ["Nama", "Harga", "Ukuran_Maks", "RGB", "Warna"],
    "Pendingin": ["Nama", "Harga", "Socket_Didukung", "TDP_Maks", "RGB"],
}
KOLOM_ANGKA = {
    "CPU": ["Harga", "TDP", "Skor_Gaming", "Skor_Editing", "Skor_Kantor"],
    "Motherboard": ["Harga"],
    "RAM": ["Harga", "Kapasitas_GB"],
    "VGA": ["Harga", "TDP", "Skor_Gaming", "Skor_Editing", "Skor_Kantor"],
    "Storage": ["Harga", "Kapasitas_GB"],
    "PSU": ["Harga", "Watt"],
    "Casing": ["Harga"],
    "Pendingin": ["Harga", "TDP_Maks"],
}
KOLOM_YA_TIDAK = {
    "CPU": ["iGPU", "Pendingin_Bawaan"], "Motherboard": ["RGB", "WiFi"], "RAM": ["RGB"],
    "VGA": ["Dedicated", "RGB"], "Storage": [], "PSU": [], "Casing": ["RGB"], "Pendingin": ["RGB"],
}


# kolom teks yang wajib terisi (jika kosong, aturan kecocokan tidak bisa dicek dengan benar)
KOLOM_TEKS_WAJIB = {
    "CPU": ["Socket"], "Motherboard": ["Socket", "Tipe_RAM", "Ukuran"], "RAM": ["Tipe_RAM"],
    "Storage": ["Tipe"], "Casing": ["Ukuran_Maks", "Warna"], "Pendingin": ["Socket_Didukung"],
}
UKURAN_VALID = {"ATX", "MATX", "ITX"}


class DataError(Exception):
    """Berisi daftar pesan kesalahan yang mudah dipahami staf toko."""
    def __init__(self, pesan):
        self.pesan = pesan if isinstance(pesan, list) else [pesan]
        super().__init__("\n".join(self.pesan))


def _ya_tidak(v):
    return str(v).strip().lower() in ("ya", "y", "yes", "true", "1")


def muat_data(sumber):
    """sumber: path file .xlsx atau file-like (hasil upload). Return dict {kategori: DataFrame}."""
    try:
        xls = pd.ExcelFile(sumber)
    except Exception as e:
        raise DataError(f"File Excel tidak bisa dibuka: {e}")
    error, hasil = [], {}
    for kat in KATEGORI:
        if kat not in xls.sheet_names:
            error.append(f"Sheet '{kat}' tidak ditemukan.")
            continue
        df = xls.parse(kat)
        df.columns = [str(c).strip() for c in df.columns]
        hilang = [c for c in KOLOM_WAJIB[kat] if c not in df.columns]
        if hilang:
            error.append(f"Sheet '{kat}': kolom {', '.join(hilang)} tidak ada.")
            continue
        df = df.dropna(subset=["Nama"]).copy()
        df["Nama"] = df["Nama"].astype(str).str.strip()
        for c in KOLOM_ANGKA[kat]:
            asli = df[c]
            df[c] = pd.to_numeric(asli, errors="coerce")
            for i in df.index[df[c].isna()]:
                error.append(f"Sheet '{kat}', produk '{df.at[i, 'Nama']}': kolom {c} kosong atau bukan angka.")
        for c in KOLOM_TEKS_WAJIB.get(kat, []):
            kosong = df[c].isna() | df[c].astype(str).str.strip().str.lower().isin(["", "nan", "none"])
            for i in df.index[kosong]:
                error.append(f"Sheet '{kat}', produk '{df.at[i, 'Nama']}': kolom {c} masih kosong.")
        for c in [x for x in ("Ukuran", "Ukuran_Maks") if x in df.columns]:
            ukuran = df[c].astype(str).str.upper().str.replace(" ", "", regex=False)
            salah = ~ukuran.isin(UKURAN_VALID) & ~df[c].isna()
            for i in df.index[salah]:
                error.append(f"Sheet '{kat}', produk '{df.at[i, 'Nama']}': kolom {c} berisi '{df.at[i, c]}', harus ATX, mATX, atau ITX.")
        for c in KOLOM_YA_TIDAK[kat]:
            df[c] = df[c].apply(_ya_tidak)
        for c in df.columns:
            if df[c].dtype == object and c not in ("Nama",):
                df[c] = df[c].astype(str).str.strip()
        if df.empty:
            error.append(f"Sheet '{kat}' belum berisi produk.")
        if df["Nama"].duplicated().any():
            dup = df.loc[df["Nama"].duplicated(), "Nama"].tolist()
            error.append(f"Sheet '{kat}': nama produk ganda: {', '.join(dup)}.")
        hasil[kat] = df.reset_index(drop=True)
    if error:
        raise DataError(error)
    return hasil
