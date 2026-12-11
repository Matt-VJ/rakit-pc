"""Membuat data/komponen.xlsx (template + data CONTOH). Jalankan: python buat_template.py
HARGA & SKOR DI SINI HANYA CONTOH - ganti dengan produk dan harga toko Anda."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
from data_loader import KOLOM_WAJIB, KOLOM_YA_TIDAK, KATEGORI

Y, T = "Ya", "Tidak"
# urutan kolom = KOLOM_WAJIB
DATA = {
"CPU": [
 ["Intel Core i3-12100", 1500000, "LGA1700", 60, Y, 6, 5, 7, Y],
 ["Intel Core i3-12100F", 1150000, "LGA1700", 58, T, 6, 5, 7, Y],
 ["Intel Core i5-12400", 2300000, "LGA1700", 65, Y, 7, 6, 8, Y],
 ["Intel Core i5-12400F", 1900000, "LGA1700", 65, T, 7, 6, 8, Y],
 ["Intel Core i5-13400F", 2900000, "LGA1700", 65, T, 8, 8, 8, Y],
 ["AMD Ryzen 3 4100", 900000, "AM4", 65, T, 5, 4, 6, Y],
 ["AMD Ryzen 5 5600G", 1900000, "AM4", 65, Y, 6, 6, 8, Y],
 ["AMD Ryzen 5 5600", 1800000, "AM4", 65, T, 8, 7, 8, Y],
 ["AMD Ryzen 7 5700X", 2600000, "AM4", 65, T, 8, 9, 9, T],
 ["AMD Ryzen 5 7600", 3300000, "AM5", 65, Y, 9, 8, 9, Y],
 ["AMD Ryzen 7 7700", 4500000, "AM5", 65, Y, 9, 9, 9, Y],
["AMD Ryzen 7 5800X", 3200000, "AM4", 105, T, 8, 9, 9, T],
 ["AMD Ryzen 7 7700X", 4800000, "AM5", 105, Y, 9, 9, 9, T],
 ["Intel Core i5-13600KF", 4000000, "LGA1700", 125, T, 9, 9, 9, T],
],
"Motherboard": [
 ["Gigabyte A520M K V2", 900000, "AM4", "DDR4", "mATX", T, T],
 ["MSI B550M Pro-VDH WiFi", 1500000, "AM4", "DDR4", "mATX", T, Y],
 ["ASUS TUF B550-Plus", 2100000, "AM4", "DDR4", "ATX", Y, T],
 ["MSI B650M Gaming WiFi", 2300000, "AM5", "DDR5", "mATX", Y, Y],
 ["ASRock B650M-HDV", 1800000, "AM5", "DDR5", "mATX", T, T],
 ["ASUS Prime H610M-K", 1100000, "LGA1700", "DDR4", "mATX", T, T],
 ["MSI B660M-A WiFi", 1700000, "LGA1700", "DDR4", "mATX", T, Y],
 ["Gigabyte B760 Gaming X", 2400000, "LGA1700", "DDR4", "ATX", Y, T],
 ["ASUS ROG Strix B760-F", 3400000, "LGA1700", "DDR5", "ATX", Y, Y],
],
"RAM": [
 ["Kingston Fury 8GB DDR4 3200", 350000, "DDR4", 8, T],
 ["Corsair Vengeance 16GB DDR4 3200", 650000, "DDR4", 16, T],
 ["TeamGroup T-Force Delta 16GB DDR4 RGB", 800000, "DDR4", 16, Y],
 ["Corsair Vengeance 32GB DDR4 3200", 1200000, "DDR4", 32, T],
 ["Kingston Fury 16GB DDR5 5200", 900000, "DDR5", 16, T],
 ["TeamGroup T-Force Delta 16GB DDR5 RGB", 1200000, "DDR5", 16, Y],
 ["Corsair Vengeance 32GB DDR5 5600", 1800000, "DDR5", 32, T],
],
"VGA": [
 ["Tanpa VGA (pakai iGPU CPU)", 0, T, 0, 1, 1, 5, T],
 ["NVIDIA GTX 1650 4GB", 1900000, Y, 75, 4, 4, 5, T],
 ["NVIDIA RTX 3050 6GB", 2600000, Y, 70, 5, 5, 5, T],
 ["AMD RX 6600 8GB", 3000000, Y, 132, 7, 6, 5, T],
 ["NVIDIA RTX 3060 12GB", 3700000, Y, 170, 7, 7, 5, T],
 ["NVIDIA RTX 4060 8GB", 4500000, Y, 115, 8, 7, 5, T],
 ["AMD RX 7600 8GB", 4000000, Y, 165, 8, 6, 5, Y],
 ["NVIDIA RTX 4060 Ti 8GB", 6000000, Y, 160, 9, 8, 5, Y],
 ["NVIDIA RTX 4070 12GB", 9000000, Y, 200, 10, 9, 5, Y],
],
"Storage": [
 ["HDD 1TB 7200rpm", 600000, "HDD", 1000],
 ["SSD SATA 256GB", 350000, "SSD SATA", 256],
 ["SSD SATA 512GB", 550000, "SSD SATA", 512],
 ["SSD NVMe 500GB", 600000, "SSD NVMe", 500],
 ["SSD NVMe 1TB", 1000000, "SSD NVMe", 1000],
 ["SSD NVMe 2TB", 1900000, "SSD NVMe", 2000],
],
"PSU": [
 ["PSU 450W Non-80+", 300000, 450],
 ["PSU 550W 80+ Bronze", 650000, 550],
 ["PSU 650W 80+ Bronze", 800000, 650],
 ["PSU 750W 80+ Gold", 1300000, 750],
 ["PSU 850W 80+ Gold", 1700000, 850],
],
"Casing": [
 ["Casing Office mATX Hitam", 300000, "mATX", T, "Hitam"],
 ["Casing Mini ITX Hitam", 700000, "ITX", T, "Hitam"],
 ["Casing Mid Tower ATX Hitam", 550000, "ATX", T, "Hitam"],
 ["Casing Mid Tower RGB Hitam", 800000, "ATX", Y, "Hitam"],
 ["Casing Mid Tower RGB Putih", 900000, "ATX", Y, "Putih"],
 ["Casing mATX Putih Tanpa RGB", 650000, "mATX", T, "Putih"],
],
"Pendingin": [
 ["Pendingin AM4 Dasar (tower kecil)", 150000, "AM4", 105, T],
 ["ID-Cooling SE-214-XT ARGB", 400000, "AM4,AM5,LGA1700", 180, Y],
 ["Cooler Master Hyper 212 Black", 450000, "AM4,AM5,LGA1700", 150, T],
 ["DeepCool AK400", 400000, "AM4,AM5,LGA1700", 220, T],
 ["Thermalright Peerless Assassin 120 SE", 600000, "AM4,AM5,LGA1700", 245, T],
 ["DeepCool AK620", 750000, "AM4,AM5,LGA1700", 260, T],
 ["AIO 240mm ARGB", 1100000, "AM4,AM5,LGA1700", 250, Y],
],
}
CATATAN = {
 "Harga": "Rupiah, angka saja tanpa titik (contoh 1800000)",
 "Socket": "Contoh: AM4, AM5, LGA1700 (penulisan harus sama antara CPU dan Motherboard)",
 "Tipe_RAM": "DDR4 atau DDR5 (harus sama antara Motherboard dan RAM)",
 "Ukuran": "ATX, mATX, atau ITX",
 "Ukuran_Maks": "Ukuran motherboard terbesar yang muat: ATX, mATX, atau ITX",
 "TDP": "Konsumsi daya dalam watt",
 "Watt": "Kapasitas PSU dalam watt",
 "iGPU": "Ya jika CPU punya grafis bawaan (biasanya tanpa huruf F)",
 "Dedicated": "Ya jika kartu grafis terpisah. Baris 'Tanpa VGA' diisi Tidak",
 "Skor_Gaming": "Skor 1-10 (10 = terbaik) untuk kebutuhan gaming",
 "Skor_Editing": "Skor 1-10 untuk editing/rendering/coding",
 "Skor_Kantor": "Skor 1-10 untuk pekerjaan kantor",
 "RGB": "Ya atau Tidak", "WiFi": "Ya atau Tidak",
 "Tipe": "HDD, SSD SATA, atau SSD NVMe",
 "Kapasitas_GB": "Kapasitas dalam GB (1TB = 1000)",
 "Warna": "Contoh: Hitam, Putih",
 "Pendingin_Bawaan": "Ya jika CPU dijual dengan pendingin (boxed). Jika Tidak, sistem otomatis mencarikan pendingin dari sheet Pendingin",
 "Socket_Didukung": "Daftar socket yang didukung pendingin, dipisah koma, contoh: AM4,AM5,LGA1700",
 "TDP_Maks": "Daya panas maksimum (watt) yang sanggup ditahan pendingin",
}

def main():
    wb = Workbook(); ws0 = wb.active; ws0.title = "Panduan"
    baris = [
     "PANDUAN MENGISI DATA TOKO",
     "",
     "1. Satu sheet = satu kategori komponen (CPU, Motherboard, RAM, VGA, Storage, PSU, Casing).",
     "2. Satu baris = satu produk yang DIJUAL toko. Semua baris dianggap tersedia.",
     "3. Produk tidak dijual lagi? Hapus barisnya. Produk baru? Tambahkan baris di bawahnya.",
     "4. Jangan mengubah nama sheet dan nama kolom (baris paling atas).",
     "5. Kolom Ya/Tidak: pilih dari dropdown. Harga: angka saja, tanpa titik/koma/Rp.",
     "6. Skor 1-10: nilai kecocokan produk untuk tiap kebutuhan (10 = terbaik).",
     "7. Penulisan Socket dan Tipe_RAM harus persis sama antar sheet (misal 'AM4' bukan 'am 4').",
     "",
     "CATATAN: data pada file ini hanya CONTOH. Ganti dengan produk, harga, dan skor toko Anda.",
     "",
     "ARTI KOLOM:",
    ]
    for b in baris: ws0.append([b])
    ws0["A1"].font = Font(bold=True, size=14)
    ws0["A11"].font = Font(bold=True, color="C00000")
    ws0["A13"].font = Font(bold=True)
    for k, v in CATATAN.items(): ws0.append([f"{k}: {v}"])
    ws0.column_dimensions["A"].width = 110
    head_fill = PatternFill("solid", fgColor="1F4E79")
    for kat in KATEGORI:
        ws = wb.create_sheet(kat)
        kolom = KOLOM_WAJIB[kat]
        ws.append(kolom)
        for r in DATA[kat]: ws.append(r)
        for i, c in enumerate(kolom, 1):
            cell = ws.cell(row=1, column=i)
            cell.font = Font(bold=True, color="FFFFFF"); cell.fill = head_fill
            cell.alignment = Alignment(horizontal="center")
            ws.column_dimensions[get_column_letter(i)].width = 42 if c == "Nama" else 16
            if c == "Harga":
                for rr in range(2, 501): ws.cell(row=rr, column=i).number_format = '#,##0'
        ws.freeze_panes = "B2"
        for c in KOLOM_YA_TIDAK[kat]:
            col = get_column_letter(kolom.index(c) + 1)
            dv = DataValidation(type="list", formula1='"Ya,Tidak"', allow_blank=True)
            ws.add_data_validation(dv); dv.add(f"{col}2:{col}500")
    wb.save("data/komponen.xlsx")
    print("data/komponen.xlsx dibuat")

if __name__ == "__main__":
    main()
