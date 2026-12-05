"""Modul services: logika bisnis & pengolahan data (Class 2)."""
from . import algorithms, storage
from .models import Barang
from .validasi import validasi_barang


class InventarisService:
    """Mengelola kumpulan Barang: CRUD, filter, sorting, searching, agregat."""

    def __init__(self, path="data/data.csv"):
        self.path = path
        self.daftar, self.baris_rusak = storage.muat_data(path)

    def simpan(self):
        """Menyimpan data ke file CSV."""
        storage.simpan_data(self.path, self.daftar)

    def cari_by_id(self, id_barang):
        """Mengambil Barang berdasarkan ID (None bila tidak ada)."""
        return next((b for b in self.daftar if b.id_barang == id_barang), None)

    def tambah(self, id_barang, nama, kategori, harga, stok):
        """Menambah barang baru. Raises ValueError jika invalid/ID duplikat."""
        data = validasi_barang(id_barang, nama, kategori, harga, stok)
        if self.cari_by_id(data[0]):
            raise ValueError(f"ID {data[0]} sudah digunakan.")
        barang = Barang(*data)
        self.daftar.append(barang)
        self.simpan()
        return barang

    def ubah(self, id_barang, nama, kategori, harga, stok):
        """Mengubah data barang yang ada."""
        barang = self.cari_by_id(id_barang)
        if barang is None:
            raise ValueError(f"ID {id_barang} tidak ditemukan.")
        _, barang.nama, barang.kategori, barang.harga, barang.stok = \
            validasi_barang(id_barang, nama, kategori, harga, stok)
        self.simpan()
        return barang

    def hapus(self, id_barang):
        """Menghapus barang berdasarkan ID."""
        barang = self.cari_by_id(id_barang)
        if barang is None:
            raise ValueError(f"ID {id_barang} tidak ditemukan.")
        self.daftar.remove(barang)
        self.simpan()

    def total_nilai(self, *barang):
        """Total nilai stok memakai *args. Tanpa argumen -> seluruh data."""
        sumber = barang if barang else self.daftar
        return sum(b.nilai_stok() for b in sumber)

    def filter(self, **kwargs):
        """Filter dinamis memakai **kwargs.

        Kunci yang didukung: kategori, harga_min, harga_max, stok_max.
        """
        hasil = list(self.daftar)
        if kwargs.get("kategori"):
            hasil = [b for b in hasil
                     if b.kategori.lower() == kwargs["kategori"].lower()]
        if kwargs.get("harga_min") is not None:
            hasil = [b for b in hasil if b.harga >= kwargs["harga_min"]]
        if kwargs.get("harga_max") is not None:
            hasil = [b for b in hasil if b.harga <= kwargs["harga_max"]]
        if kwargs.get("stok_max") is not None:
            hasil = [b for b in hasil if b.stok <= kwargs["stok_max"]]
        return hasil

    def cari(self, kata, data=None):
        """Mencari kata kunci pada nama, ID, dan kategori."""
        return algorithms.linear_search(
            self.daftar if data is None else data,
            kata, "nama", "id_barang", "kategori")

    def urutkan(self, kolom, menurun=False, data=None):
        """Mengurutkan berdasarkan kolom dengan merge sort + lambda key."""
        if kolom not in ("id_barang", "nama", "kategori", "harga", "stok"):
            raise ValueError("Kolom tidak dikenal.")
        sumber = self.daftar if data is None else data
        if kolom in ("nama", "kategori", "id_barang"):
            key = lambda b: getattr(b, kolom).lower()
        else:
            key = lambda b: getattr(b, kolom)
        return algorithms.merge_sort(sumber, key=key, reverse=menurun)

    def id_berikutnya(self, prefix="B"):
        """Membuat ID otomatis berikutnya, contoh 'B021' (untuk form tambah)."""
        angka = [int(b.id_barang[len(prefix):]) for b in self.daftar
                 if b.id_barang.startswith(prefix)
                 and b.id_barang[len(prefix):].isdigit()]
        return f"{prefix}{(max(angka) if angka else 0) + 1:03d}"

    def kategori_unik(self):
        """Daftar kategori unik terurut (untuk dropdown filter)."""
        return sorted({b.kategori for b in self.daftar})
