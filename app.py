import os
import random

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from benchmark import (
    buat_daftar_n,
    muat_data_kunjungan,
    bandingkan_satu_target,
    jalankan_benchmark,
)

FOLDER_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

WARNA_ITERATIF = "#2e9b74"
WARNA_REKURSIF = "#9b2f72"
WARNA_TEORI = "#8a8f98"

TIM = [
    ("Aghnia Fasya Launita", "103012500227"),
    ("Mariza Syalzabilla", "103012500305"),
    ("Qhikiza Alicia", "103012500336"),
]

st.set_page_config(
    page_title="Analisis Kompleksitas Algoritma",
    page_icon="🧭",
    layout="wide",
)


CSS = """
<style>
.block-container { max-width: 1150px; padding-top: 2.5rem; }

.hero { text-align: center; margin-bottom: 1.2rem; }
.hero .baris-1 {
    font-size: 2.9rem; font-weight: 800; line-height: 1.1; letter-spacing: -0.02em;
    background: linear-gradient(90deg, #c4744c 0%, #c9a24a 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero .baris-2 { font-size: 2.9rem; font-weight: 800; line-height: 1.15; letter-spacing: -0.02em; }
.hero .sub { opacity: 0.7; font-size: 1.05rem; max-width: 720px; margin: 0.7rem auto 0 auto; line-height: 1.6; }
.hijau { color: #2e9b74; font-weight: 700; }
.magenta { color: #c2508a; font-weight: 700; }
.pil-wrap { display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; margin-top: 1rem; }
.pil { background: rgba(128, 128, 128, 0.14); border-radius: 999px; padding: 6px 16px; font-size: 0.9rem; }

.judul-kartu { font-size: 1.15rem; font-weight: 700; margin: 0; }
.judul-kartu::before { content: "●"; opacity: 0.35; font-size: 0.65rem; margin-right: 10px; vertical-align: middle; }

.kepala { display: flex; align-items: center; gap: 14px; margin-bottom: 12px; }
.ikon { width: 46px; height: 46px; border-radius: 12px; display: flex; align-items: center;
        justify-content: center; font-size: 1.35rem; font-weight: 700; flex-shrink: 0; }
.ikon-hijau { background: rgba(46, 155, 116, 0.16); color: #2e9b74; }
.ikon-magenta { background: rgba(194, 80, 138, 0.16); color: #c2508a; }
.nama-metode { font-size: 1.25rem; font-weight: 700; line-height: 1.2; }
.sub-metode { opacity: 0.65; font-size: 0.88rem; }
.lencana { margin-left: auto; border-radius: 999px; padding: 4px 12px; font-size: 0.8rem; font-weight: 600; white-space: nowrap; }
.lencana-hijau { background: rgba(46, 155, 116, 0.16); color: #2e9b74; }
.lencana-magenta { background: rgba(194, 80, 138, 0.16); color: #c2508a; }

.baris { display: flex; justify-content: space-between; align-items: center;
         background: rgba(128, 128, 128, 0.08); border-radius: 10px; padding: 12px 16px; margin-bottom: 8px; }
.baris .label { opacity: 0.75; }
.baris .nilai { font-family: ui-monospace, 'SFMono-Regular', Menlo, monospace; font-weight: 700; font-size: 1.3rem; }
.baris .nilai-kecil { font-family: ui-monospace, 'SFMono-Regular', Menlo, monospace; font-weight: 600; }
.garis-hijau { border-left: 4px solid #2e9b74; }
.garis-magenta { border-left: 4px solid #c2508a; }
.kotak-info { background: rgba(128, 128, 128, 0.08); border-radius: 10px; padding: 12px 16px; font-size: 0.93rem; line-height: 1.7; margin-bottom: 0.8rem; }

.ringkasan { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
.ringkasan .label { opacity: 0.65; font-size: 0.88rem; }
.ringkasan .isi { font-size: 1.25rem; font-weight: 700; font-family: ui-monospace, 'SFMono-Regular', Menlo, monospace; }
.ringkasan .kecil { opacity: 0.6; font-size: 0.78rem; }
@media (max-width: 800px) {
    .ringkasan { grid-template-columns: repeat(2, 1fr); }
    .hero .baris-1, .hero .baris-2 { font-size: 2rem; }
}

button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(90deg, #c4744c 0%, #c9a24a 100%) !important;
    border: none !important; color: #ffffff !important;
}
button[data-testid="stBaseButton-primary"] p { font-weight: 700 !important; }
button[data-testid="stBaseButton-primary"]:hover { filter: brightness(1.06); }

.catatan { background: rgba(201, 162, 74, 0.12); border-radius: 10px; padding: 10px 14px; font-size: 0.9rem; line-height: 1.6; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


@st.cache_data(show_spinner="Memuat dataset...")
def ambil_data():
    data_terurut, detail, laporan = muat_data_kunjungan(FOLDER_DATA)
    return data_terurut, detail, laporan


@st.cache_data(show_spinner=False)
def ambil_benchmark(pengulangan, n_maksimal):
    data_terurut, detail, laporan = ambil_data()
    daftar_n = []
    for n in buat_daftar_n(len(data_terurut)):
        if n <= n_maksimal:
            daftar_n.append(n)
    return jalankan_benchmark(data_terurut, daftar_n=daftar_n, pengulangan=pengulangan,
                              ikut_linear=False,
                              daftar_skenario=["Best", "Worst", "Average"])


def format_angka(nilai, desimal=3):
    teks = f"{nilai:,.{desimal}f}"
    teks = teks.replace(",", "#").replace(".", ",").replace("#", ".")
    return teks


def format_angka_bulat(nilai):
    return format_angka(nilai, 0)


def format_rupiah(nilai):
    if nilai == 0:
        return "Gratis"
    return "Rp" + format_angka(nilai, 0)


def kode_formatnya_benar(kode):
    bagian = kode.split("-")
    if len(bagian) != 4:
        return False
    panjang_seharusnya = [2, 3, 3, 1]
    for i in range(4):
        if len(bagian[i]) != panjang_seharusnya[i] or not bagian[i].isdigit():
            return False
    return True


def acak_kode():
    data_terurut, detail, laporan = ambil_data()
    n = st.session_state["ukuran_n"]
    st.session_state["kode_cari"] = random.choice(data_terurut[:n])


def html_kartu_metode(nama, keterangan, warna, ikon, hasil_metode, label_langkah, menang, info, target):
    lencana = ""
    if menang:
        lencana = f'<span class="lencana lencana-{warna}">⚡ Lebih Cepat</span>'

    if hasil_metode["indeks"] == -1:
        isi_hasil = "<b>Tidak ditemukan.</b> Kode tidak ada di data yang dicari."
        teks_indeks = "-1"
    else:
        isi_hasil = (f"<b>{info['nama']}</b> · {info['kota']} · {info['kategori']}<br>"
                     f"Rating {format_angka(info['rating_destinasi'], 1)} · "
                     f"{format_rupiah(info['harga'])} · {info['jumlah_kunjungan']} kunjungan")
        teks_indeks = format_angka(hasil_metode["indeks"], 0)

    return (
        f'<div class="kepala"><div class="ikon ikon-{warna}">{ikon}</div>'
        f'<div><div class="nama-metode">{nama}</div><div class="sub-metode">{keterangan}</div></div>'
        f'{lencana}</div>'
        f'<div class="baris garis-{warna}"><span class="label">🕒 Waktu eksekusi</span>'
        f'<span class="nilai">{format_angka(hasil_metode["waktu_us"], 3)} µs</span></div>'
        f'<div class="baris"><span class="label"># {label_langkah}</span>'
        f'<span class="nilai-kecil">{hasil_metode["jumlah_perbandingan"]} langkah</span></div>'
        f'<div class="baris"><span class="label">📌 Indeks ditemukan</span>'
        f'<span class="nilai-kecil">{teks_indeks}</span></div>'
        f'<div class="kotak-info">{isi_hasil}</div>'
    )


def grafik_dasar(judul, keterangan, label_x, label_y):
    fig = go.Figure()
    fig.update_layout(
        title=dict(text=f"{judul}<br><sup>{keterangan}</sup>"),
        height=400,
        margin=dict(l=55, r=90, t=75, b=90),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="top", y=-0.22, xanchor="center", x=0.5),
    )
    fig.update_xaxes(title=label_x)
    fig.update_yaxes(title=label_y, rangemode="tozero")
    return fig


def tambah_garis(fig, x, y, nama, warna, putus_putus=False, satuan="µs"):
    if putus_putus:
        gaya = "dash"
        simbol = "diamond"
    else:
        gaya = "solid"
        simbol = "circle"
    fig.add_trace(go.Scatter(
        x=x, y=y, name=nama, mode="lines+markers",
        line=dict(color=warna, width=2, dash=gaya),
        marker=dict(size=8, symbol=simbol, color=warna),
        hovertemplate="%{y:.3f} " + satuan + "<extra>" + nama + "</extra>",
    ))
    fig.add_annotation(x=x[-1], y=y[-1], text=nama, showarrow=False, xanchor="left", xshift=8)


def grafik_rentang(jejak, n):
    fig = go.Figure()
    daftar_langkah = []
    daftar_tengah = []
    for baris in jejak:
        langkah = baris["langkah"]
        lebar = baris["batas_atas"] - baris["batas_bawah"] + 1
        fig.add_trace(go.Scatter(
            x=[baris["batas_bawah"], baris["batas_atas"]], y=[langkah, langkah],
            mode="lines", line=dict(color=WARNA_TEORI, width=6), showlegend=False,
            hovertemplate=(f"Langkah {langkah}<br>batas_bawah = {baris['batas_bawah']}"
                           f"<br>batas_atas = {baris['batas_atas']}<br>sisa data = {lebar}<extra></extra>"),
        ))
        daftar_langkah.append(langkah)
        daftar_tengah.append(baris["tengah"])
    fig.add_trace(go.Scatter(
        x=daftar_tengah, y=daftar_langkah, mode="markers", showlegend=False,
        marker=dict(size=11, color=WARNA_ITERATIF),
        hovertemplate="tengah = %{x}<extra></extra>",
    ))
    fig.update_layout(
        title="Rentang pencarian per langkah (separuh data dibuang setiap langkah)",
        height=120 + 30 * len(jejak),
        margin=dict(l=55, r=30, t=55, b=50),
    )
    fig.update_xaxes(title="Indeks data", range=[-n * 0.02, n * 1.02])
    fig.update_yaxes(title="Langkah ke-", autorange="reversed", dtick=1)
    return fig


try:
    data_terurut, detail, laporan = ambil_data()
except FileNotFoundError as error:
    st.error(f"❌ {error}")
    st.info("Pastikan folder `data/` berisi `tourism_with_id.csv` dan `tourism_rating.csv` hasil ekstrak archive.zip.")
    st.stop()

if "kode_cari" not in st.session_state:
    st.session_state["kode_cari"] = "23-433-006-1"
if "ukuran_n" not in st.session_state:
    st.session_state["ukuran_n"] = len(data_terurut)


st.markdown(
    '<div class="hero">'
    '<div class="baris-1">Analisis Kompleksitas</div>'
    '<div class="baris-2">Pencarian Destinasi Wisata</div>'
    '<div class="sub">Membandingkan Binary Search <span class="hijau">Iteratif</span> dan '
    '<span class="magenta">Rekursif</span> untuk mencari data kunjungan wisata Indonesia '
    'yang sudah diurutkan berdasarkan jumlah kunjungan.</div>'
    '<div class="pil-wrap">'
    '<span class="pil">🔎 O(log n)</span>'
    f'<span class="pil">🗺️ {format_angka(len(data_terurut), 0)} data asli (sudah dibersihkan)</span>'
    '<span class="pil">⏱️ Median 15 putaran</span>'
    '</div></div>',
    unsafe_allow_html=True,
)

with st.expander("👥 Tim Pengembang"):
    kolom_tim = st.columns(len(TIM))
    for i in range(len(TIM)):
        nama, nim = TIM[i]
        kolom_tim[i].markdown(f"**{nama}**  \n`{nim}`")

with st.container(border=True):
    st.markdown('<p class="judul-kartu">Cari Kode Kunjungan</p>', unsafe_allow_html=True)
    st.text_input("Kode Kunjungan", key="kode_cari", label_visibility="collapsed",
                  placeholder="format KK-PPP-UUU-U, contoh 23-433-006-1")

    kolom_n, kolom_ulang, kolom_metode = st.columns([2.2, 1, 1.4])
    with kolom_n:
        st.select_slider("Ukuran data (n)", options=buat_daftar_n(len(data_terurut)), key="ukuran_n",
                         format_func=format_angka_bulat)
    with kolom_ulang:
        pengulangan = st.number_input("Pengulangan", min_value=10, max_value=10000,
                                      value=1000, step=100)
    with kolom_metode:
        pilihan_metode = st.pills("Algoritma", ["Iteratif", "Rekursif"],
                                  selection_mode="multi", default=["Iteratif", "Rekursif"])

    kolom_acak, kolom_jalan = st.columns([1, 1.6])
    with kolom_acak:
        st.button("🎲 Kode Acak", on_click=acak_kode, width="stretch")
    with kolom_jalan:
        tombol_jalan = st.button("▷ Hitung Kompleksitas", type="primary", width="stretch")

    st.caption(f"Catatan: pencarian pada {format_angka(st.session_state['ukuran_n'], 0)} data pertama "
               f"(diurutkan: jumlah kunjungan → Place_Id → User_Id → urutan). Setiap algoritma "
               f"dijalankan {format_angka(pengulangan, 0)}x per putaran untuk mengukur rata-rata waktu.")
    st.caption(f"Data cleaning: {format_angka(laporan['kunjungan_awal'], 0)} kunjungan awal → "
               f"{laporan['dibuang_duplikat']} duplikat, {laporan['dibuang_kosong']} data kosong, dan "
               f"{laporan['dibuang_tidak_valid']} data tidak valid dibuang → "
               f"{format_angka(laporan['kunjungan_bersih'], 0)} kunjungan bersih. "
               f"{laporan['kolom_dibuang']} kolom destinasi yang tidak dipakai juga dibuang.")


if tombol_jalan:
    target = st.session_state["kode_cari"].strip()
    n = st.session_state["ukuran_n"]

    if target == "":
        st.error("⚠️ Kode Kunjungan tidak boleh kosong. Ketik kode atau tekan Kode Acak.")
    elif len(pilihan_metode) == 0:
        st.error("⚠️ Pilih minimal satu algoritma: Iteratif atau Rekursif.")
    else:
        if not kode_formatnya_benar(target):
            st.warning("Format kode sebaiknya KK-PPP-UUU-U (contoh 23-433-006-1). "
                       "Pencarian tetap dijalankan, tapi kemungkinan besar tidak ditemukan.")
        data_n = data_terurut[:n]
        with st.spinner("Menjalankan pencarian..."):
            hasil = bandingkan_satu_target(data_n, target, pengulangan)
        with st.spinner("Mengukur running time untuk berbagai ukuran n..."):
            hasil_benchmark = ambil_benchmark(pengulangan, n)

        st.session_state["hasil"] = {
            "hasil": hasil,
            "target": target,
            "n": n,
            "pengulangan": pengulangan,
            "benchmark": hasil_benchmark,
            "iteratif": "Iteratif" in pilihan_metode,
            "rekursif": "Rekursif" in pilihan_metode,
        }


if "hasil" not in st.session_state:
    st.stop()

simpanan = st.session_state["hasil"]
hasil = simpanan["hasil"]
target = simpanan["target"]
n = simpanan["n"]
jumlah_ulang = simpanan["pengulangan"]
hasil_benchmark = simpanan["benchmark"]
tampil_iteratif = simpanan["iteratif"]
tampil_rekursif = simpanan["rekursif"]
dua_metode = tampil_iteratif and tampil_rekursif

info = None
if target in detail:
    info = detail[target]

if hasil["iteratif"]["indeks"] == -1 and info is not None:
    st.info(f"💡 Kode {target} sebenarnya ada di data lengkap, tapi posisinya di luar "
            f"{format_angka(n, 0)} data pertama. Geser ukuran data (n) lebih besar.")

kartu = []
if tampil_iteratif:
    kartu.append(("Iteratif", "Loop-based · O(log n)", "hijau", "⟳", hasil["iteratif"],
                  "Jumlah perbandingan", hasil["pemenang"] == "Iteratif"))
if tampil_rekursif:
    kartu.append(("Rekursif", "Call stack · O(log n)", "magenta", "⑂", hasil["rekursif"],
                  "Kedalaman rekursi", hasil["pemenang"] == "Rekursif"))

daftar_kolom = st.columns(len(kartu))
for i in range(len(kartu)):
    nama, keterangan, warna, ikon, hasil_metode, label_langkah, menang = kartu[i]
    if not dua_metode:
        menang = False
    with daftar_kolom[i]:
        with st.container(border=True):
            st.markdown(html_kartu_metode(nama, keterangan, warna, ikon, hasil_metode,
                                          label_langkah, menang, info, target),
                        unsafe_allow_html=True)

if dua_metode:
    teks_pemenang = hasil["pemenang"]
    teks_selisih = format_angka(hasil["selisih_us"], 3) + " µs"
    kali = max(hasil["rasio"], 1 / hasil["rasio"])
    teks_kali = f"{format_angka(kali, 2)}x lebih cepat"
else:
    teks_pemenang = "-"
    teks_selisih = "-"
    teks_kali = "pilih kedua algoritma untuk membandingkan"

with st.container(border=True):
    st.markdown(
        '<div class="ringkasan">'
        f'<div><div class="label">Jumlah data (n)</div><div class="isi">{format_angka(n, 0)}</div></div>'
        f'<div><div class="label">Metode benchmark</div><div class="isi">Median {format_angka(jumlah_ulang, 0)}x</div>'
        '<div class="kecil">15 putaran bergiliran</div></div>'
        f'<div><div class="label">Selisih waktu</div><div class="isi">{teks_selisih}</div></div>'
        f'<div><div class="label">Pemenang</div><div class="isi">{teks_pemenang}</div>'
        f'<div class="kecil">{teks_kali}</div></div>'
        '</div>',
        unsafe_allow_html=True,
    )

jejak = hasil["iteratif"]["jejak"]
if len(jejak) > 0:
    with st.expander(f"👣 Jejak langkah pencarian ({len(jejak)} langkah)"):
        st.plotly_chart(grafik_rentang(jejak, n), width="stretch")
        st.caption("Iteratif dan rekursif menghasilkan langkah yang persis sama; "
                   "pada rekursif, nomor langkah = kedalaman pemanggilan fungsi.")
        tabel_jejak = pd.DataFrame(jejak)
        tabel_jejak = tabel_jejak.rename(columns={"nilai_tengah": "data[tengah]"})
        st.dataframe(tabel_jejak, hide_index=True, width="stretch")


INFO_SKENARIO = {
    "Terburuk (worst case)": {
        "kode": "Worst",
        "singkat": "worst case",
        "penjelasan": "target tidak ada di data, jadi pencarian berjalan sampai daerah pencarian habis",
        "catatan_operasi": "jumlah perbandingan = ⌊log₂n⌋ + 1, yaitu Θ(log n). "
                           "Ini yang menentukan kelas kompleksitas O(log n).",
    },
    "Terbaik (best case)": {
        "kode": "Best",
        "singkat": "best case",
        "penjelasan": "target tepat di indeks tengah, jadi langsung ketemu di langkah pertama",
        "catatan_operasi": "jumlah perbandingan selalu 1 berapa pun n-nya, yaitu Θ(1).",
    },
    "Rata-rata (average case)": {
        "kode": "Average",
        "singkat": "average case",
        "penjelasan": "rata-rata dari 100 target acak yang ada di data",
        "catatan_operasi": "jumlah perbandingan rata-rata mendekati log₂n − 1, "
                           "jadi tetap Θ(log n), hanya sedikit di bawah worst case.",
    },
}

with st.container(border=True):
    st.markdown('<p class="judul-kartu">Analisis Running Time</p>', unsafe_allow_html=True)
    pilihan_skenario = st.radio(
        "Skenario pengujian",
        ["Terburuk (worst case)", "Terbaik (best case)", "Rata-rata (average case)"],
        horizontal=True,
        help="Jumlah langkah pencarian biner bergantung pada posisi target, "
             "jadi running time diuji dalam tiga skenario.",
    )
    info_skenario = INFO_SKENARIO[pilihan_skenario]
    st.caption(f"Skenario {info_skenario['singkat']}: {info_skenario['penjelasan']}. Diuji untuk n = 1 sampai {format_angka(n, 0)}.")

kode_skenario = info_skenario["kode"]

daftar_n = []
waktu_iter = []
waktu_rek = []
hasil_skenario = []
for baris in hasil_benchmark:
    if baris["skenario"] == kode_skenario:
        hasil_skenario.append(baris)
        daftar_n.append(baris["n"])
        waktu_iter.append(baris["waktu_iteratif_us"])
        waktu_rek.append(baris["waktu_rekursif_us"])


with st.container(border=True):
    fig = grafik_dasar("Grafik Perbandingan Running Time",
                       f"Iteratif vs rekursif, {info_skenario['singkat']} (µs per pencarian)",
                       "Ukuran data (n)", "Waktu (µs)")
    if tampil_iteratif:
        tambah_garis(fig, daftar_n, waktu_iter, "Iteratif", WARNA_ITERATIF)
    if tampil_rekursif:
        tambah_garis(fig, daftar_n, waktu_rek, "Rekursif", WARNA_REKURSIF, putus_putus=True)
    fig.update_layout(height=460)
    st.plotly_chart(fig, width="stretch")

    if kode_skenario == "Best":
        teks_kurva = ('<b>Bentuk kurva:</b> hampir datar, karena setiap pencarian hanya butuh '
                      '1 langkah berapa pun n-nya (Θ(1)). Di sini rekursif bisa sedikit lebih cepat: '
                      'ia hanya dipanggil sekali lalu langsung selesai, sedangkan iteratif tetap '
                      'menyiapkan loop dan variabel penghitung lebih dulu.')
    else:
        teks_kurva = ('<b>Bentuk kurva:</b> naik cepat di n kecil lalu makin landai, '
                      'ciri khas fungsi logaritma Θ(log n). Rekursif umumnya sedikit lebih tinggi karena '
                      'overhead pemanggilan fungsi (call stack).')
    st.markdown(f'<div class="catatan">{teks_kurva}<br><b>Jumlah langkah:</b> '
                f'{info_skenario["catatan_operasi"]} Iteratif dan rekursif selalu butuh langkah yang sama.</div>',
                unsafe_allow_html=True)


with st.container(border=True):
    st.markdown('<p class="judul-kartu">Tabel Perbandingan Running Time</p>', unsafe_allow_html=True)
    st.caption(f"Skenario {info_skenario['singkat']} ({info_skenario['penjelasan']}) untuk n = 1 sampai {format_angka(n, 0)}.")

    baris_tabel = []
    for baris in hasil_skenario:
        isi = {"n": baris["n"]}
        if tampil_iteratif:
            isi["Iteratif (µs)"] = round(baris["waktu_iteratif_us"], 3)
        if tampil_rekursif:
            isi["Rekursif (µs)"] = round(baris["waktu_rekursif_us"], 3)
        if dua_metode:
            isi["Selisih (µs)"] = round(baris["selisih_us"], 3)
            isi["Rekursif ÷ Iteratif"] = round(baris["rasio_rek_per_iter"], 2)
            isi["Lebih cepat"] = baris["pemenang"]

        if kode_skenario == "Worst":
            isi["Jumlah perbandingan"] = int(baris["jumlah_operasi"])
            isi["Teori ⌊log₂n⌋+1"] = baris["teori_log2n_plus_1"]
        elif kode_skenario == "Best":
            isi["Jumlah perbandingan"] = int(baris["jumlah_operasi"])
            isi["Teori"] = 1
        else:
            isi["Rata-rata perbandingan"] = round(baris["jumlah_operasi"], 2)
            isi["log₂n"] = round(baris["log2_n"], 2)
        baris_tabel.append(isi)

    tabel_running_time = pd.DataFrame(baris_tabel)
    st.dataframe(tabel_running_time, hide_index=True, width="stretch")
    st.download_button("⬇️ Unduh tabel (CSV)", tabel_running_time.to_csv(index=False).encode("utf-8"),
                       file_name=f"running_time_{kode_skenario.lower()}_case.csv", mime="text/csv")

st.caption("Dataset: Indonesia Tourism Destination (Kaggle, aprabowo) · Python, Streamlit, Plotly")
