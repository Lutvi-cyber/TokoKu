"""Modul algorithms: algoritma pengurutan dan pencarian buatan sendiri.

Refactoring: versi awal memakai bubble sort O(n^2) dan linear search;
versi akhir memakai merge sort O(n log n) dan binary search.
"""


def bubble_sort(data, key=lambda x: x):
    """[VERSI AWAL] Bubble sort O(n^2). Disimpan untuk perbandingan refactoring."""
    hasil = list(data)
    n = len(hasil)
    for i in range(n):
        for j in range(0, n - i - 1):
            if key(hasil[j]) > key(hasil[j + 1]):
                hasil[j], hasil[j + 1] = hasil[j + 1], hasil[j]
    return hasil


def merge_sort(data, key=lambda x: x, reverse=False):
    """Merge sort O(n log n), stabil.

    Args:
        data: iterable yang diurutkan.
        key: fungsi (lambda) pengambil nilai pembanding.
        reverse: True untuk urutan menurun.
    Returns:
        list baru yang sudah terurut (data asli tidak diubah).
    """
    data = list(data)
    if len(data) <= 1:
        return data
    tengah = len(data) // 2
    kiri = merge_sort(data[:tengah], key, reverse)
    kanan = merge_sort(data[tengah:], key, reverse)
    return _gabung(kiri, kanan, key, reverse)


def _gabung(kiri, kanan, key, reverse):
    """Helper: menggabungkan dua list terurut menjadi satu."""
    hasil, i, j = [], 0, 0
    while i < len(kiri) and j < len(kanan):
        a, b = key(kiri[i]), key(kanan[j])
        ambil_kiri = a >= b if reverse else a <= b
        if ambil_kiri:
            hasil.append(kiri[i]); i += 1
        else:
            hasil.append(kanan[j]); j += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


def linear_search(data, kata, *fields):
    """Pencarian linear (substring, tidak case-sensitive) pada field tertentu.

    Args:
        data: list objek.
        kata: kata kunci.
        *fields: nama atribut yang dicari (contoh: "nama", "kategori").
    """
    kata = kata.lower().strip()
    return [d for d in data
            if any(kata in str(getattr(d, f)).lower() for f in fields)]


def binary_search(data_terurut, target, key=lambda x: x):
    """Binary search O(log n) pada data yang SUDAH terurut naik berdasarkan key.

    Returns:
        indeks elemen, atau -1 bila tidak ditemukan.
    """
    kiri, kanan = 0, len(data_terurut) - 1
    while kiri <= kanan:
        tengah = (kiri + kanan) // 2
        nilai = key(data_terurut[tengah])
        if nilai == target:
            return tengah
        if nilai < target:
            kiri = tengah + 1
        else:
            kanan = tengah - 1
    return -1
