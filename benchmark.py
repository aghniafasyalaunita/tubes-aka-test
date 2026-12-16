import gc
import math
import os
import random
import statistics
import time

import pandas as pd

from algoritma import (
    pencarian_biner_iteratif,
    pencarian_biner_rekursif,
    cari_rekursif,
    pencarian_linear,
)

DAFTAR_N = [1, 10, 20, 50, 100, 200, 500, 1000, 2000, 2500, 5000, 7500]


def buat_daftar_n(jumlah_data):
    daftar = []
    for n in DAFTAR_N:
        if n < jumlah_data:
            daftar.append(n)
    daftar.append(jumlah_data)
    return daftar

KODE_TIDAK_ADA = "99-999-999-9"


KOLOM_DESTINASI_DIPAKAI = ["Place_Id", "Place_Name", "Category", "City", "Price", "Rating"]
KOLOM_RATING_DIPAKAI = ["User_Id", "Place_Id", "Place_Ratings"]


def bersihkan_data(tabel_destinasi, tabel_rating):
    laporan = {"kunjungan_awal": len(tabel_rating), "destinasi_awal": len(tabel_destinasi)}

    destinasi = tabel_destinasi[KOLOM_DESTINASI_DIPAKAI]
    rating = tabel_rating[KOLOM_RATING_DIPAKAI]
    laporan["kolom_dibuang"] = len(tabel_destinasi.columns) - len(KOLOM_DESTINASI_DIPAKAI)

    jumlah_sebelum = len(destinasi) + len(rating)
    destinasi = destinasi.dropna()
    rating = rating.dropna()
    laporan["dibuang_kosong"] = jumlah_sebelum - (len(destinasi) + len(rating))

    jumlah_sebelum = len(rating)
    place_id_valid = rating["Place_Id"].isin(destinasi["Place_Id"])
    rating_valid = (rating["Place_Ratings"] >= 1) & (rating["Place_Ratings"] <= 5)
    rating = rating[place_id_valid & rating_valid]
    laporan["dibuang_tidak_valid"] = jumlah_sebelum - len(rating)

    jumlah_sebelum = len(rating)
    rating = rating.drop_duplicates()
    laporan["dibuang_duplikat"] = jumlah_sebelum - len(rating)

    laporan["kunjungan_bersih"] = len(rating)
    laporan["destinasi_bersih"] = len(destinasi)
    return destinasi, rating, laporan


def muat_data_kunjungan(folder_data="data"):
    file_destinasi = os.path.join(folder_data, "tourism_with_id.csv")
    file_rating = os.path.join(folder_data, "tourism_rating.csv")

    for nama_file in [file_destinasi, file_rating]:
        if not os.path.exists(nama_file):
            raise FileNotFoundError(
                f"File {nama_file} tidak ditemukan. Ekstrak archive.zip ke folder '{folder_data}/'.")

    tabel_destinasi = pd.read_csv(file_destinasi)
    tabel_rating = pd.read_csv(file_rating)

    tabel_destinasi, tabel_rating, laporan = bersihkan_data(tabel_destinasi, tabel_rating)

    info_destinasi = {}
    for i in range(len(tabel_destinasi)):
        baris = tabel_destinasi.iloc[i]
        info_destinasi[int(baris["Place_Id"])] = {
            "nama": baris["Place_Name"],
            "kota": baris["City"],
            "kategori": baris["Category"],
            "rating": float(baris["Rating"]),
            "harga": int(baris["Price"]),
        }

    daftar_user = tabel_rating["User_Id"].tolist()
    daftar_tempat = tabel_rating["Place_Id"].tolist()
    daftar_nilai = tabel_rating["Place_Ratings"].tolist()

    jumlah_kunjungan = {}
    for i in range(len(daftar_tempat)):
        tempat = daftar_tempat[i]
        if tempat in jumlah_kunjungan:
            jumlah_kunjungan[tempat] = jumlah_kunjungan[tempat] + 1
        else:
            jumlah_kunjungan[tempat] = 1

    detail = {}
    hitung_pasangan = {}
    for i in range(len(daftar_tempat)):
        user = daftar_user[i]
        tempat = daftar_tempat[i]

        pasangan = (tempat, user)
        if pasangan in hitung_pasangan:
            hitung_pasangan[pasangan] = hitung_pasangan[pasangan] + 1
        else:
            hitung_pasangan[pasangan] = 1
        urutan = hitung_pasangan[pasangan]

        kode = f"{jumlah_kunjungan[tempat]:02d}-{tempat:03d}-{user:03d}-{urutan}"

        info = info_destinasi[tempat]
        detail[kode] = {
            "kode": kode,
            "nama": info["nama"],
            "kota": info["kota"],
            "kategori": info["kategori"],
            "rating_destinasi": info["rating"],
            "harga": info["harga"],
            "jumlah_kunjungan": jumlah_kunjungan[tempat],
            "place_id": tempat,
            "user_id": user,
            "rating_user": daftar_nilai[i],
        }

    data_terurut = sorted(detail.keys())
    return data_terurut, detail, laporan


def ukur_sekali(metode, data_terurut, daftar_target, lewat):
    gc.disable()
    try:
        if metode == "iteratif":
            mulai = time.perf_counter_ns()
            for ulang in range(lewat):
                for target in daftar_target:
                    pencarian_biner_iteratif(data_terurut, target)
            selesai = time.perf_counter_ns()
        elif metode == "rekursif":
            mulai = time.perf_counter_ns()
            for ulang in range(lewat):
                for target in daftar_target:
                    pencarian_biner_rekursif(data_terurut, target, 0, len(data_terurut) - 1)
            selesai = time.perf_counter_ns()
        else:
            mulai = time.perf_counter_ns()
            for ulang in range(lewat):
                for target in daftar_target:
                    pencarian_linear(data_terurut, target)
            selesai = time.perf_counter_ns()
    finally:
        gc.enable()

    total_pencarian = lewat * len(daftar_target)
    return (selesai - mulai) / total_pencarian


def hitung_lewat(pengulangan, daftar_target):
    lewat = pengulangan // len(daftar_target)
    if lewat < 1:
        lewat = 1
    return lewat


def pemanasan(data_terurut, daftar_target):
    for ulang in range(20):
        for target in daftar_target[:50]:
            pencarian_biner_iteratif(data_terurut, target)
            pencarian_biner_rekursif(data_terurut, target, 0, len(data_terurut) - 1)


def ukur_dua_metode(data_terurut, daftar_target, pengulangan=1000, putaran=15):
    lewat = hitung_lewat(pengulangan, daftar_target)
    pemanasan(data_terurut, daftar_target)

    catatan_iter = []
    catatan_rek = []
    for p in range(putaran):
        if p % 2 == 0:
            catatan_iter.append(ukur_sekali("iteratif", data_terurut, daftar_target, lewat))
            catatan_rek.append(ukur_sekali("rekursif", data_terurut, daftar_target, lewat))
        else:
            catatan_rek.append(ukur_sekali("rekursif", data_terurut, daftar_target, lewat))
            catatan_iter.append(ukur_sekali("iteratif", data_terurut, daftar_target, lewat))

    return statistics.median(catatan_iter), statistics.median(catatan_rek)


def bandingkan_satu_target(data_terurut, target, pengulangan=1000):
    jejak_iter = []
    jejak_rek = []
    indeks_iter, perbandingan_iter = pencarian_biner_iteratif(data_terurut, target, jejak_iter)
    indeks_rek, perbandingan_rek = cari_rekursif(data_terurut, target, jejak_rek)

    waktu_iter_ns, waktu_rek_ns = ukur_dua_metode(data_terurut, [target], pengulangan)

    hasil = {
        "iteratif": {
            "indeks": indeks_iter,
            "jumlah_perbandingan": perbandingan_iter,
            "waktu_us": waktu_iter_ns / 1000,
            "jejak": jejak_iter,
        },
        "rekursif": {
            "indeks": indeks_rek,
            "jumlah_perbandingan": perbandingan_rek,
            "waktu_us": waktu_rek_ns / 1000,
            "jejak": jejak_rek,
        },
    }

    if waktu_iter_ns <= waktu_rek_ns:
        hasil["pemenang"] = "Iteratif"
    else:
        hasil["pemenang"] = "Rekursif"
    hasil["selisih_us"] = abs(waktu_rek_ns - waktu_iter_ns) / 1000
    hasil["rasio"] = waktu_rek_ns / waktu_iter_ns
    return hasil


def teori_perbandingan(n):
    if n < 1:
        return 0
    return math.floor(math.log2(n)) + 1


def jalankan_benchmark(data_lengkap, daftar_n=None, pengulangan=1000,
                       putaran=15, jumlah_target_acak=100, ikut_linear=True,
                       daftar_skenario=["Best", "Worst", "Average"]):
    acak = random.Random(2026)

    if daftar_n is None:
        daftar_n = buat_daftar_n(len(data_lengkap))

    semua_kasus = []
    for n in daftar_n:
        data = data_lengkap[:n]
        tengah = (n - 1) // 2
        target_acak = []
        for i in range(jumlah_target_acak):
            target_acak.append(data[acak.randint(0, n - 1)])

        skenario = {
            "Best": [data[tengah]],
            "Worst": [KODE_TIDAK_ADA],
            "Average": target_acak,
        }
        for nama_skenario in daftar_skenario:
            kasus = {
                "n": n,
                "skenario": nama_skenario,
                "data": data,
                "target": skenario[nama_skenario],
                "lewat": hitung_lewat(pengulangan, skenario[nama_skenario]),
                "catatan_iter": [],
                "catatan_rek": [],
                "catatan_linear": [],
            }
            semua_kasus.append(kasus)
            pemanasan(data, kasus["target"])

    for p in range(putaran):
        for kasus in semua_kasus:
            data = kasus["data"]
            target = kasus["target"]
            lewat = kasus["lewat"]
            if p % 2 == 0:
                kasus["catatan_iter"].append(ukur_sekali("iteratif", data, target, lewat))
                kasus["catatan_rek"].append(ukur_sekali("rekursif", data, target, lewat))
            else:
                kasus["catatan_rek"].append(ukur_sekali("rekursif", data, target, lewat))
                kasus["catatan_iter"].append(ukur_sekali("iteratif", data, target, lewat))

            if ikut_linear and kasus["skenario"] == "Worst":
                kasus["catatan_linear"].append(ukur_sekali("linear", data, target, 20))

    semua_baris = []
    for kasus in semua_kasus:
        n = kasus["n"]
        waktu_iter = statistics.median(kasus["catatan_iter"])
        waktu_rek = statistics.median(kasus["catatan_rek"])

        total_perbandingan = 0
        for target in kasus["target"]:
            indeks, perbandingan = pencarian_biner_iteratif(kasus["data"], target)
            total_perbandingan = total_perbandingan + perbandingan
        rata_perbandingan = total_perbandingan / len(kasus["target"])

        if waktu_iter <= waktu_rek:
            pemenang = "Iteratif"
        else:
            pemenang = "Rekursif"

        baris = {
            "n": n,
            "skenario": kasus["skenario"],
            "waktu_iteratif_us": waktu_iter / 1000,
            "waktu_rekursif_us": waktu_rek / 1000,
            "selisih_us": (waktu_rek - waktu_iter) / 1000,
            "rasio_rek_per_iter": waktu_rek / waktu_iter,
            "pemenang": pemenang,
            "jumlah_operasi": rata_perbandingan,
            "teori_log2n_plus_1": teori_perbandingan(n),
            "log2_n": math.log2(n),
            "waktu_linear_us": None,
            "operasi_linear": None,
        }
        if len(kasus["catatan_linear"]) > 0:
            baris["waktu_linear_us"] = statistics.median(kasus["catatan_linear"]) / 1000
            baris["operasi_linear"] = n
        semua_baris.append(baris)

    return semua_baris


def regresi_linear(daftar_x, daftar_y):
    banyak = len(daftar_x)
    rata_x = sum(daftar_x) / banyak
    rata_y = sum(daftar_y) / banyak

    atas = 0
    bawah = 0
    for i in range(banyak):
        atas = atas + (daftar_x[i] - rata_x) * (daftar_y[i] - rata_y)
        bawah = bawah + (daftar_x[i] - rata_x) ** 2
    a = atas / bawah
    b = rata_y - a * rata_x

    sisa = 0
    total = 0
    for i in range(banyak):
        tebakan = a * daftar_x[i] + b
        sisa = sisa + (daftar_y[i] - tebakan) ** 2
        total = total + (daftar_y[i] - rata_y) ** 2
    r_kuadrat = 1 - sisa / total
    return a, b, r_kuadrat


def bukti_log_n(hasil_benchmark, skenario="Worst"):
    daftar_n = []
    daftar_log = []
    waktu = {"iteratif": [], "rekursif": []}
    operasi = []
    teori = []
    for baris in hasil_benchmark:
        if baris["skenario"] == skenario:
            daftar_n.append(baris["n"])
            daftar_log.append(baris["log2_n"])
            waktu["iteratif"].append(baris["waktu_iteratif_us"])
            waktu["rekursif"].append(baris["waktu_rekursif_us"])
            operasi.append(baris["jumlah_operasi"])
            teori.append(baris["teori_log2n_plus_1"])

    hasil = {"n": daftar_n}
    for metode in ["iteratif", "rekursif"]:
        a, b, r2_log = regresi_linear(daftar_log, waktu[metode])
        a_t, b_t, r2_teori = regresi_linear(teori, waktu[metode])
        a_n, b_n, r2_n = regresi_linear(daftar_n, waktu[metode])

        per_log = []
        per_operasi = []
        for i in range(len(daftar_n)):
            if daftar_log[i] > 0:
                per_log.append(waktu[metode][i] / daftar_log[i])
            else:
                per_log.append(None)
            per_operasi.append(waktu[metode][i] / operasi[i])

        hasil[metode] = {
            "a": a, "b": b, "r2_log": r2_log,
            "r2_teori": r2_teori,
            "r2_linear": r2_n,
            "waktu_per_log2n": per_log,
            "waktu_per_operasi": per_operasi,
        }
    return hasil


def buat_tabel(hasil_benchmark, skenario):
    baris_tabel = []
    for baris in hasil_benchmark:
        if baris["skenario"] == skenario:
            baris_tabel.append({
                "n": baris["n"],
                "Iteratif (µs)": round(baris["waktu_iteratif_us"], 3),
                "Rekursif (µs)": round(baris["waktu_rekursif_us"], 3),
                "Selisih (µs)": round(baris["selisih_us"], 3),
                "Rasio Rek/Iter": round(baris["rasio_rek_per_iter"], 2),
                "Pemenang": baris["pemenang"],
                "Jumlah Operasi": round(baris["jumlah_operasi"], 2),
                "Teori ⌊log₂n⌋+1": baris["teori_log2n_plus_1"],
            })
    return pd.DataFrame(baris_tabel)


def ringkasan_teori():
    iteratif = r"""
**1. Ukuran input:** $n$ = banyaknya data kunjungan yang sudah terurut.

**2. Operasi dasar:** perbandingan `target` dengan `data_terurut[tengah]` di dalam `while`.

**3. Apakah bergantung pada isi data?** Ya, bergantung pada posisi target, jadi dihitung best, worst, dan average case.

**4. Worst case** (target tidak ada / ditemukan di langkah terakhir).
Misalkan $n = 2^k$. Setiap putaran, daerah pencarian tinggal separuh:

$$n \rightarrow \frac{n}{2} \rightarrow \frac{n}{2^2} \rightarrow \dots \rightarrow \frac{n}{2^k} = 1$$

Jadi ada $k+1$ putaran, masing-masing 1 perbandingan:

$$C_{worst}(n) = \sum_{i=1}^{k+1} 1 = (k+1) - 1 + 1 = k + 1$$

Karena $n = 2^k \Rightarrow k = \log_2 n$, maka $C_{worst}(n) = \log_2 n + 1$.
Untuk $n$ sembarang: $C_{worst}(n) = \lfloor \log_2 n \rfloor + 1$.

**Bukti Θ:** untuk semua $n \ge 2$,
$$1 \cdot \log_2 n \;\le\; \lfloor \log_2 n \rfloor + 1 \;\le\; 2 \cdot \log_2 n$$
dengan $c_1 = 1$, $c_2 = 2$, $n_0 = 2$. Jadi $C_{worst}(n) \in O(\log n)$, $\Omega(\log n)$, sehingga $\Theta(\log n)$.

**5. Best case:** target tepat di tengah, 1 perbandingan, $C_{best}(n) = 1 \in \Theta(1)$.

**6. Average case:** untuk target yang ada di data, rata-ratanya sekitar $\log_2 n - 1$ perbandingan, jadi $C_{avg}(n) \in \Theta(\log n)$. (Bandingkan dengan kolom "Jumlah Operasi" skenario Average di tabel.)
"""

    rekursif = r"""
**1. Ukuran input:** $n$ = banyaknya data di daerah pencarian.

**2. Operasi dasar:** perbandingan `target` dengan `data_terurut[tengah]` di setiap pemanggilan.

**3. Relasi rekurensi (worst case).** Setiap pemanggilan melakukan 1 perbandingan, lalu memanggil dirinya sendiri untuk separuh data:

$$C(n) = \begin{cases} 1, & n = 1 \\ C\left(\left\lfloor \frac{n}{2} \right\rfloor\right) + 1, & n > 1 \end{cases}$$

**4. Penyelesaian dengan substitusi berulang.** Misalkan $n = 2^k$:

$$C(2^k) = C(2^{k-1}) + 1$$

$$= C(2^{k-2}) + 2$$

$$= C(2^{k-3}) + 3$$

$$\vdots$$

$$= C(2^{k-i}) + i$$

$$\vdots$$

$$= C(2^{0}) + k = C(1) + k = 1 + k$$

Karena $k = \log_2 n$, maka $C(n) = \log_2 n + 1 \in \Theta(\log n)$. Hasilnya sama persis dengan versi iteratif.

**5. Verifikasi Teorema Master.** Bentuk umum $T(n) = a\,T(n/b) + f(n)$ dengan $f(n) \in \Theta(n^d)$:

$$a = 1 \;(\text{1 pemanggilan}),\quad b = 2 \;(\text{data dibagi 2}),\quad d = 0 \;(f(n) = c = \Theta(n^0))$$

Karena $a = b^d \Rightarrow 1 = 2^0$, maka $T(n) \in \Theta(n^d \log n) = \Theta(n^0 \log n) = \Theta(\log n)$.

**6. Best case:** target di tengah pada pemanggilan pertama, langsung kembali, $\Theta(1)$.
"""

    ruang = r"""
| | Iteratif | Rekursif |
|---|---|---|
| Memori tambahan | beberapa variabel (`batas_bawah`, `batas_atas`, `tengah`) | satu *stack frame* per pemanggilan yang belum selesai |
| Kompleksitas ruang | $O(1)$ | $O(\log n)$ |
| Untuk n = 10.000 | tetap 3 variabel | sampai 14 frame menumpuk di call stack |

*Call stack* = tumpukan memori tempat komputer menyimpan pemanggilan fungsi yang belum selesai. Batas bawaan Python sekitar 1000 frame, jadi 14 frame masih sangat aman.
"""

    kesimpulan = r"""
- Kedua algoritma melakukan **jumlah perbandingan yang sama persis**, yaitu $\lfloor \log_2 n \rfloor + 1$ di worst case, sehingga **kelas kompleksitas waktunya sama: $\Theta(\log n)$**. Best case keduanya $\Theta(1)$.
- Perbedaan waktu nyata hanya ada di **konstanta**: $T(n) \approx c_{op} \cdot C(n)$ (materi Time Complexity). Nilai $c_{op}$ rekursif lebih besar karena *overhead* pemanggilan fungsi (menyimpan parameter dan alamat kembali ke call stack).
- Dari sisi memori, iteratif lebih hemat: $O(1)$ dibanding $O(\log n)$.
- **Rekomendasi:** untuk implementasi nyata, versi iteratif lebih dianjurkan. Versi rekursif tetap berguna karena lebih dekat dengan definisi matematisnya (bagi dua, lalu cari lagi).
"""
    return {"iteratif": iteratif, "rekursif": rekursif, "ruang": ruang, "kesimpulan": kesimpulan}


if __name__ == "__main__":
    data_terurut, detail, laporan = muat_data_kunjungan("data")
    print("=== Pembersihan data ===")
    print(f"Kunjungan awal      : {laporan['kunjungan_awal']}")
    print(f"Kolom dibuang       : {laporan['kolom_dibuang']} (kolom destinasi yang tidak dipakai)")
    print(f"Dibuang (kosong)    : {laporan['dibuang_kosong']}")
    print(f"Dibuang (tidak valid): {laporan['dibuang_tidak_valid']}")
    print(f"Dibuang (duplikat)  : {laporan['dibuang_duplikat']}")
    print(f"Kunjungan bersih    : {laporan['kunjungan_bersih']}\n")
    print(f"Total data: {len(data_terurut)} kode kunjungan (sudah terurut)")
    print("Contoh:", data_terurut[0], "...", data_terurut[-1])

    mulai = time.perf_counter()
    hasil = jalankan_benchmark(data_terurut, pengulangan=1000)
    print(f"Benchmark selesai dalam {time.perf_counter() - mulai:.1f} detik\n")

    for skenario in ["Best", "Worst", "Average"]:
        print(f"=== Skenario {skenario} ===")
        print(buat_tabel(hasil, skenario).to_string(index=False))
        print()

    bukti = bukti_log_n(hasil, "Worst")
    for metode in ["iteratif", "rekursif"]:
        b = bukti[metode]
        print(f"{metode}: waktu = {b['a']:.4f}·log2(n) + {b['b']:.4f} µs | "
              f"R² vs log2(n) = {b['r2_log']:.4f} | R² vs ⌊log2 n⌋+1 = {b['r2_teori']:.4f} | "
              f"R² vs n = {b['r2_linear']:.4f}")
        print("   waktu per perbandingan (µs):",
              [round(x, 4) for x in b["waktu_per_operasi"]])
        print("   waktu / log2(n) (µs):",
              [None if x is None else round(x, 4) for x in b["waktu_per_log2n"]])

    print("\nLinear (worst):")
    for baris in hasil:
        if baris["skenario"] == "Worst":
            print(f"  n={baris['n']:>5}  linear={baris['waktu_linear_us']:.2f} µs")
