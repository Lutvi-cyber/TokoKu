"""Modul storage: baca/tulis CSV secara permanen dengan with open()."""
import csv
import os

from .models import Barang
from .validasi import validasi_barang

KOLOM = ["id_barang", "nama", "kategori", "harga", "stok"]


def muat_data(path):
    """Membaca CSV ('r') menjadi list Barang.

    File hilang -> dibuat baru (kosong). Baris corrupt dilewati.
    Returns:
        tuple (list_barang, jumlah_baris_rusak).
    """
    hasil, rusak = [], 0
    try:
        with open(path, "r", newline="", encoding="utf-8") as f:
            for baris in csv.DictReader(f):
                try:
                    hasil.append(Barang(*validasi_barang(
                        baris["id_barang"], baris["nama"], baris["kategori"],
                        baris["harga"], baris["stok"])))
                except (ValueError, KeyError, AssertionError):
                    rusak += 1  # baris corrupt tidak membuat aplikasi crash
    except FileNotFoundError:
        simpan_data(path, [])  # buat file baru bila hilang
    return hasil, rusak


def simpan_data(path, daftar):
    """Menulis seluruh data ke CSV ('w') agar permanen."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=KOLOM)
        writer.writeheader()
        for b in daftar:
            writer.writerow(b.to_dict())


def catat_log(path, pesan):
    """Menambahkan satu baris log ke file teks ('a')."""
    with open(path, "a", encoding="utf-8") as f:
        f.write(pesan + "\n")
