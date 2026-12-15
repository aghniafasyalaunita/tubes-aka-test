def catat_jejak(jejak, batas_bawah, tengah, batas_atas, nilai_tengah, target):
    if nilai_tengah == target:
        keputusan = "Ketemu"
    elif target < nilai_tengah:
        keputusan = "Cari ke kiri"
    else:
        keputusan = "Cari ke kanan"

    baris = {
        "langkah": len(jejak) + 1,
        "batas_bawah": batas_bawah,
        "tengah": tengah,
        "batas_atas": batas_atas,
        "nilai_tengah": nilai_tengah,
        "keputusan": keputusan,
    }
    jejak.append(baris)


def pencarian_biner_iteratif(data_terurut, target, jejak=None):
    batas_bawah = 0
    batas_atas = len(data_terurut) - 1
    jumlah_perbandingan = 0

    while batas_bawah <= batas_atas:
        tengah = (batas_bawah + batas_atas) // 2
        nilai_tengah = data_terurut[tengah]
        jumlah_perbandingan = jumlah_perbandingan + 1

        if jejak is not None:
            catat_jejak(jejak, batas_bawah, tengah, batas_atas, nilai_tengah, target)

        if nilai_tengah == target:
            return tengah, jumlah_perbandingan
        elif target < nilai_tengah:
            batas_atas = tengah - 1
        else:
            batas_bawah = tengah + 1

    return -1, jumlah_perbandingan


def pencarian_biner_rekursif(data_terurut, target, batas_bawah, batas_atas, jejak=None):
    if batas_bawah > batas_atas:
        return -1, 0

    tengah = (batas_bawah + batas_atas) // 2
    nilai_tengah = data_terurut[tengah]

    if jejak is not None:
        catat_jejak(jejak, batas_bawah, tengah, batas_atas, nilai_tengah, target)

    if nilai_tengah == target:
        return tengah, 1

    if target < nilai_tengah:
        indeks, perbandingan = pencarian_biner_rekursif(
            data_terurut, target, batas_bawah, tengah - 1, jejak)
    else:
        indeks, perbandingan = pencarian_biner_rekursif(
            data_terurut, target, tengah + 1, batas_atas, jejak)

    return indeks, perbandingan + 1


def cari_rekursif(data_terurut, target, jejak=None):
    batas_atas = len(data_terurut) - 1
    return pencarian_biner_rekursif(data_terurut, target, 0, batas_atas, jejak)


def pencarian_linear(data_terurut, target):
    jumlah_perbandingan = 0

    for i in range(len(data_terurut)):
        jumlah_perbandingan = jumlah_perbandingan + 1
        if data_terurut[i] == target:
            return i, jumlah_perbandingan

    return -1, jumlah_perbandingan


PSEUDOCODE_ITERATIF = """\
function PencarianBinerIteratif(data_terurut : array[0..n-1] of string,
                                n : integer, target : string) → integer
{ Mengembalikan indeks target di data_terurut, atau -1 jika tidak ada.
  Syarat: data_terurut sudah terurut menaik. }

Kamus
    batas_bawah, batas_atas, tengah : integer
    jumlah_perbandingan             : integer

Algoritma
    batas_bawah ← 0
    batas_atas  ← n - 1
    jumlah_perbandingan ← 0
    while (batas_bawah ≤ batas_atas) do
        tengah ← (batas_bawah + batas_atas) div 2
        jumlah_perbandingan ← jumlah_perbandingan + 1
        if (data_terurut[tengah] = target) then
            → tengah                              { ketemu }
        else if (target < data_terurut[tengah]) then
            batas_atas ← tengah - 1               { buang separuh kanan }
        else
            batas_bawah ← tengah + 1              { buang separuh kiri }
        endif
    endwhile
    → -1                                          { tidak ditemukan }
endfunction
"""

PSEUDOCODE_REKURSIF = """\
function PencarianBinerRekursif(data_terurut : array[0..n-1] of string,
                                target : string,
                                batas_bawah, batas_atas : integer) → integer
{ Mengembalikan indeks target di data_terurut[batas_bawah..batas_atas],
  atau -1 jika tidak ada. Panggilan awal: batas_bawah = 0, batas_atas = n-1. }

Kamus
    tengah : integer

Algoritma
    if (batas_bawah > batas_atas) then
        → -1                                      { basis: daerah kosong }
    endif
    tengah ← (batas_bawah + batas_atas) div 2
    if (data_terurut[tengah] = target) then
        → tengah                                  { basis: ketemu }
    else if (target < data_terurut[tengah]) then
        → PencarianBinerRekursif(data_terurut, target, batas_bawah, tengah - 1)
    else
        → PencarianBinerRekursif(data_terurut, target, tengah + 1, batas_atas)
    endif
endfunction
"""
