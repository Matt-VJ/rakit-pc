"""Asisten Rakit PC - tampilan Streamlit. Jalankan: streamlit run app.py"""
import io
import os
import pandas as pd
import streamlit as st

from data_loader import muat_data, DataError, KATEGORI
from bobot import hitung_bobot, normalisasi, PILIHAN_KEBUTUHAN, KOMPONEN_BOBOT
from ga import cari_terbaik, saran_upgrade
from kompatibilitas import perlu_pendingin

FILE_DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "komponen.xlsx")
st.set_page_config(page_title="Asisten Rakit PC", page_icon="🖥️", layout="wide")


def rp(x):
    return "Rp" + f"{x:,.0f}".replace(",", ".")


def preferensi_belum_terpenuhi(rakitan, pref):
    """Daftar preferensi (WiFi/RGB/warna) yang tidak terpenuhi oleh rakitan terpilih."""
    pesan = []
    if pref.get("wifi") and not rakitan["Motherboard"]["WiFi"]:
        pesan.append("WiFi: motherboard terpilih tidak memiliki WiFi.")
    if pref.get("rgb"):
        kat = ["Motherboard", "RAM", "VGA", "Casing"] + (["Pendingin"] if perlu_pendingin(rakitan) else [])
        n = sum(1 for k in kat if rakitan[k]["RGB"])
        if n == 0:
            pesan.append("RGB: tidak ada komponen berlampu RGB pada rakitan ini.")
        elif n < len(kat):
            pesan.append(f"RGB: {n} dari {len(kat)} komponen berlampu RGB.")
    warna = pref.get("warna") or []
    if warna and str(rakitan["Casing"]["Warna"]).lower() not in [w.lower() for w in warna]:
        pesan.append(f"Warna casing: casing terpilih berwarna {rakitan['Casing']['Warna']}, bukan {', '.join(warna)}.")
    return pesan


def ringkas(kat, r):
    if kat == "CPU":
        return (f"Socket {r['Socket']} | {int(r['TDP'])}W" + (" | iGPU" if r["iGPU"] else "")
                + ("" if r["Pendingin_Bawaan"] else " | tanpa pendingin bawaan"))
    if kat == "Pendingin":
        return f"Socket {r['Socket_Didukung']} | maks {int(r['TDP_Maks'])}W" + (" | RGB" if r["RGB"] else "")
    if kat == "Motherboard":
        return f"{r['Socket']} | {r['Tipe_RAM']} | {r['Ukuran']}" + (" | WiFi" if r["WiFi"] else "") + (" | RGB" if r["RGB"] else "")
    if kat == "RAM":
        return f"{r['Tipe_RAM']} | {int(r['Kapasitas_GB'])}GB" + (" | RGB" if r["RGB"] else "")
    if kat == "VGA":
        return (f"{int(r['TDP'])}W" if r["Dedicated"] else "Grafis bawaan CPU") + (" | RGB" if r["RGB"] else "")
    if kat == "Storage":
        return f"{r['Tipe']} | {int(r['Kapasitas_GB'])}GB"
    if kat == "PSU":
        return f"{int(r['Watt'])}W"
    return f"Maks {r['Ukuran_Maks']} | {r['Warna']}" + (" | RGB" if r["RGB"] else "")


# ---------------- data ----------------
def ambil_data():
    return muat_data(FILE_DEFAULT)


try:
    DATA = ambil_data()
except DataError as e:
    st.error("Data toko belum bisa dipakai:")
    for p in e.pesan:
        st.write("- " + p)
    st.stop()
except FileNotFoundError:
    st.error("File data/komponen.xlsx tidak ditemukan. Jalankan 'python buat_template.py' untuk membuatnya.")
    st.stop()

# ---------------- sidebar: input ----------------
st.sidebar.title("🖥️ Asisten Rakit PC")
mode = st.sidebar.radio("Mode", ["Awam", "Paham"], help="Awam: cukup isi kebutuhan & budget. Paham: boleh mengunci komponen yang sudah dipilih.")
pilihan = st.sidebar.multiselect("Kebutuhan", PILIHAN_KEBUTUHAN, default=["Gaming"])
teks = st.sidebar.text_input("Deskripsi tambahan (opsional)", placeholder="contoh: coding sambil bikin game")
budget = st.sidebar.number_input("Budget (Rp)", min_value=1_000_000, max_value=1_000_000_000, value=10_000_000, step=500_000,
                                 help="Total dana untuk satu unit PC. Bisa diketik langsung.")

kunci_nama = {}
if mode == "Paham":
    st.sidebar.markdown("**Kunci komponen** (kosongkan jika ingin dicarikan)")
    for kat in [k for k in KATEGORI if k != "Pendingin"]:     # pendingin dipilih otomatis oleh sistem
        pil = st.sidebar.selectbox(kat, ["(otomatis)"] + DATA[kat]["Nama"].tolist(), key=f"kunci_{kat}")
        if pil != "(otomatis)":
            kunci_nama[kat] = pil

st.sidebar.markdown("**Preferensi tambahan**")
st.sidebar.caption("Warna casing (boleh pilih lebih dari satu; kosongkan jika bebas)")
warna_pilih = [w for w in sorted(DATA["Casing"]["Warna"].unique().tolist())
               if st.sidebar.checkbox(f"Casing warna {w}", key=f"warna_{w}")]
pref = {
    "rgb": st.sidebar.checkbox("Ingin RGB"),
    "wifi": st.sidebar.checkbox("Ingin WiFi pada motherboard"),
    "warna": warna_pilih,
}

bobot, keb = hitung_bobot(pilihan, teks)
NAMA_BOBOT = {"cpu": "Prosesor (CPU)", "gpu": "Kartu grafis (VGA)", "ram": "RAM", "ssd": "Penyimpanan"}
st.sidebar.markdown("**Prioritas komponen (otomatis)**")
st.sidebar.caption(" | ".join(f"{NAMA_BOBOT[k]} {v*100:.0f}%" for k, v in bobot.items()))
st.sidebar.caption("Makin besar persennya, makin besar uang yang diprioritaskan untuk komponen itu.")

with st.sidebar.expander("⚙️ Pengaturan lanjutan (tidak wajib)"):
    st.caption("Kalau ragu, biarkan saja. Pengaturan bawaan sudah cukup baik.")
    st.markdown("**Atur prioritas sendiri**")
    if st.checkbox("Ubah prioritas komponen secara manual",
                   help="Dipakai jika pembagian prioritas otomatis di atas kurang sesuai dengan keinginan pelanggan."):
        sig = "_".join(keb)
        manual = {k: st.slider(NAMA_BOBOT[k], 0, 100, int(round(bobot[k] * 100)), key=f"w_{k}_{sig}") for k in KOMPONEN_BOBOT}
        if sum(manual.values()) > 0:
            bobot = normalisasi(manual)
    st.markdown("**Pengaturan algoritma (Genetic Algorithm)**")
    st.caption("Untuk demo dan pengujian. Nilai lebih besar = pencarian lebih teliti tetapi sedikit lebih lama.")
    populasi = st.slider("Ukuran populasi", 20, 200, 50, 10, help="Jumlah kandidat rakitan yang dicoba di setiap generasi.")
    generasi = st.slider("Jumlah generasi", 20, 300, 100, 10, help="Berapa kali kandidat 'berevolusi' menjadi lebih baik.")
    n_run = st.slider("Jumlah percobaan", 1, 10, 5, help="Pencarian diulang beberapa kali, lalu diambil hasil terbaik.")

cari = st.sidebar.button("🔍 Cari / Cari Ulang Rakitan", type="primary")

# ---------------- proses ----------------
if cari:
    kunci_idx = {k: int(DATA[k].index[DATA[k]["Nama"] == n][0]) for k, n in kunci_nama.items()}
    with st.spinner("Algoritma genetika sedang mencari rakitan terbaik..."):
        hasil = cari_terbaik(DATA, bobot, keb, pref, budget, kunci=kunci_idx or None,
                             n_run=n_run, ukuran_populasi=populasi, generasi=generasi)
    st.session_state["hasil"] = {
        "hasil": hasil, "budget": budget, "bobot": bobot, "keb": keb, "pref": pref, "kunci": list(kunci_nama),
        "saran": saran_upgrade(DATA, hasil, bobot, keb, pref, budget, kunci=list(kunci_nama)),
    }

tab1, tab2 = st.tabs(["Rekomendasi", "Data Toko"])

with tab1:
    st.title("Asisten Rakit PC")
    S = st.session_state.get("hasil")
    if not S:
        st.info("Isi kebutuhan dan budget di panel kiri, lalu klik **Cari / Cari Ulang Rakitan**.")
    else:
        h, bud = S["hasil"], S["budget"]
        butuh_pendingin = perlu_pendingin(h["rakitan"])
        st.caption(f"Kebutuhan: {', '.join(S['keb'])} | Budget: {rp(bud)}" + (f" | Terkunci: {', '.join(S['kunci'])}" if S["kunci"] else ""))
        if h.get("pengulangan", 0) > 0:
            st.caption(f"Catatan: hasil awal belum valid sehingga algoritma diulang {h['pengulangan']} kali.")
        gagal = [(n, ket) for n, ok, ket in h["status"] if not ok]
        if h["sisa"] < 0:
            st.error(f"Budget belum cukup. Rakitan termurah yang paling mendekati berharga {rp(h['total'])} "
                     f"(kurang {rp(-h['sisa'])}). Naikkan budget atau kurangi komponen yang dikunci.")
        elif gagal:
            st.warning("Rakitan belum sepenuhnya kompatibel: " + "; ".join(f"{n} ({k})" for n, k in gagal)
                       + ". Biasanya karena komponen yang dikunci saling tidak cocok. Ubah kunci lalu cari ulang.")
        else:
            st.success("Rakitan ditemukan dan semua pengecekan kompatibilitas lolos.")

        if butuh_pendingin:
            st.info(f"CPU {h['rakitan']['CPU']['Nama']} tidak menyertakan pendingin, jadi sistem otomatis menambahkan "
                    f"pendingin {h['rakitan']['Pendingin']['Nama']} ({rp(h['rakitan']['Pendingin']['Harga'])}) ke dalam total.")

        belum = preferensi_belum_terpenuhi(h["rakitan"], S["pref"])
        if belum:
            st.info("Sebagian preferensi belum terpenuhi, biasanya karena budget atau tidak ada produk yang cocok. " + " ".join(belum))

        c1, c2, c3 = st.columns(3)
        c1.metric("Total harga", rp(h["total"]))
        c2.metric("Sisa budget", rp(h["sisa"]))
        c3.metric("Skor kecocokan (0-100)", f"{h['skor']:.1f}")

        baris = []
        for k in KATEGORI:
            r = h["rakitan"][k]
            if k == "Pendingin" and not butuh_pendingin:
                baris.append({"Komponen": "Pendingin", "Produk": "Pendingin bawaan CPU",
                              "Spesifikasi": "Sudah termasuk dalam paket CPU", "Harga": rp(0)})
            else:
                baris.append({"Komponen": k + (" 🔒" if k in S["kunci"] else "") + (" (otomatis)" if k == "Pendingin" else ""),
                              "Produk": r["Nama"], "Spesifikasi": ringkas(k, r), "Harga": rp(r["Harga"])})
        df_hasil = pd.DataFrame(baris)
        st.dataframe(df_hasil, hide_index=True)
        st.download_button("Unduh rakitan (CSV)", df_hasil.to_csv(index=False).encode("utf-8-sig"), "rakitan_pc.csv", "text/csv")

        with st.expander("Status kompatibilitas", expanded=True):
            st.dataframe(pd.DataFrame([{"Aturan": n, "Status": "✅ Lolos" if ok else "❌ Gagal", "Keterangan": ket}
                                       for n, ok, ket in h["status"]]), hide_index=True)

        st.subheader("Saran tambahan")
        if S["saran"]:
            st.write("💡 " + S["saran"])
        elif h["sisa"] > 0:
            st.write(f"Sisa budget {rp(h['sisa'])}. Tidak ada penggantian komponen tunggal yang menaikkan skor secara berarti.")
        else:
            st.write("Tidak ada saran tambahan.")
        st.caption("Belum cocok? Ubah preferensi (misalnya RGB/WiFi/warna), budget, atau kunci komponen di panel kiri, lalu klik Cari Ulang.")

        st.subheader("Grafik evolusi fitness")
        df_grafik = pd.DataFrame({"Fitness terbaik": h["riwayat"]}, index=range(1, len(h["riwayat"]) + 1))
        try:
            st.line_chart(df_grafik, x_label="Generasi", y_label="Nilai fitness terbaik")
        except TypeError:                      # Streamlit versi lama belum mendukung label sumbu
            st.line_chart(df_grafik)
        st.caption("Kurva naik dari generasi ke generasi menunjukkan algoritma genetika semakin menemukan rakitan yang lebih baik.")

with tab2:
    st.subheader("Data produk toko (dari Excel)")
    st.write("Staf toko cukup mengedit file data/komponen.xlsx (ubah harga, tambah baris produk baru, hapus produk yang tidak dijual). Sheet dan nama kolom jangan diubah. Setelah disimpan, muat ulang halaman ini.")
    with open(FILE_DEFAULT, "rb") as f:
        st.download_button("Unduh file Excel saat ini", f.read(), "komponen.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    for kat in KATEGORI:
        with st.expander(f"{kat} ({len(DATA[kat])} produk)"):
            st.dataframe(DATA[kat], hide_index=True)
