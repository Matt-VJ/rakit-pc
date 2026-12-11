"""Aturan kompatibilitas. Dipakai di fungsi fitness (penalti) dan untuk menampilkan status."""
URUTAN_UKURAN = {"ITX": 1, "MATX": 2, "ATX": 3}
FAKTOR_PUNCAK_CPU = 1.3 # CPU saat boost bisa menarik daya di atas TDP
BATAS_BEBAN_PSU = 0.65  # beban puncak maksimal 65% kapasitas PSU (aman & efisien)
MARGIN_PENDINGIN = 1.2  # kemampuan pendingin harus >= 120% TDP CPU
DAYA_LAIN = 100         # perkiraan daya motherboard, RAM, storage, kipas, RGB, perangkat USB (watt)


def _u(x):
    return URUTAN_UKURAN.get(str(x).upper().replace(" ", ""), 0)


def perlu_pendingin(rakitan):
    """True jika CPU terpilih TIDAK menyertakan pendingin sehingga pendingin terpisah dibutuhkan."""
    return not bool(rakitan["CPU"]["Pendingin_Bawaan"])


def _socket_didukung(cpu, pend):
    return str(cpu["Socket"]).upper() in [x.strip().upper() for x in str(pend["Socket_Didukung"]).split(",")]


def pendingin_cocok(cpu, pend):
    """Cocok jika mendukung socket CPU dan sanggup menahan panas (TDP) CPU."""
    return _socket_didukung(cpu, pend) and float(pend["TDP_Maks"]) >= float(cpu["TDP"]) * MARGIN_PENDINGIN


def beban_puncak(rakitan):
    """Perkiraan daya puncak seluruh komponen (watt). Monitor tidak dihitung karena memakai kabel listrik sendiri."""
    return rakitan["CPU"]["TDP"] * FAKTOR_PUNCAK_CPU + rakitan["VGA"]["TDP"] + DAYA_LAIN


def daya_disarankan(rakitan):
    """Watt minimum PSU agar beban puncak tidak melebihi BATAS_BEBAN_PSU."""
    return beban_puncak(rakitan) / BATAS_BEBAN_PSU


def cek(rakitan):
    """rakitan: dict {kategori: baris(dict/Series)}. Return list (nama_aturan, lolos:bool, keterangan)."""
    c, m, r = rakitan["CPU"], rakitan["Motherboard"], rakitan["RAM"]
    v, p, k = rakitan["VGA"], rakitan["PSU"], rakitan["Casing"]
    hasil = []
    ok = str(c["Socket"]).upper() == str(m["Socket"]).upper()
    hasil.append(("Socket CPU = Motherboard", ok, f"{c['Socket']} vs {m['Socket']}"))
    ok = str(m["Tipe_RAM"]).upper() == str(r["Tipe_RAM"]).upper()
    hasil.append(("Tipe RAM cocok", ok, f"{m['Tipe_RAM']} vs {r['Tipe_RAM']}"))
    butuh = daya_disarankan(rakitan)
    ok = p["Watt"] >= butuh
    hasil.append(("Daya PSU cukup", ok, f"PSU {int(p['Watt'])}W | beban puncak ~{int(beban_puncak(rakitan))}W | disarankan >= {int(butuh)}W"))
    ok = _u(m["Ukuran"]) <= _u(k["Ukuran_Maks"])
    hasil.append(("Motherboard muat di casing", ok, f"{m['Ukuran']} di casing maks {k['Ukuran_Maks']}"))
    ok = bool(v["Dedicated"]) or bool(c["iGPU"])
    hasil.append(("Ada output layar", ok, "VGA terpisah" if v["Dedicated"] else ("iGPU CPU" if c["iGPU"] else "CPU tanpa iGPU dan tanpa VGA")))
    if perlu_pendingin(rakitan):
        pn = rakitan["Pendingin"]
        ok = pendingin_cocok(c, pn)
        if ok:
            ket = f"{pn['Nama']}: cocok"
        elif not _socket_didukung(c, pn):
            ket = f"{pn['Nama']}: socket {c['Socket']} tidak didukung"
        else:
            ket = f"{pn['Nama']}: menahan {int(pn['TDP_Maks'])}W, disarankan >= {int(c['TDP'] * MARGIN_PENDINGIN)}W untuk CPU {int(c['TDP'])}W"
        hasil.append(("Pendingin cocok dengan CPU", ok, ket))
    else:
        hasil.append(("Pendingin cocok dengan CPU", True, "Memakai pendingin bawaan CPU"))
    return hasil


def jumlah_pelanggaran(rakitan):
    return sum(1 for _, ok, _ in cek(rakitan) if not ok)
