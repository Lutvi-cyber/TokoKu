"""Unit test (unittest) untuk logika data, searching, sorting, dan file.
Dijalankan tanpa UI:  python -m unittest discover -v
"""
import os
import tempfile
import unittest

from inventaris import algorithms, storage
from inventaris.services import InventarisService
from inventaris.validasi import validasi_barang


class TestInventaris(unittest.TestCase):
    """Kumpulan pengujian untuk InventarisService dan modul pendukung."""

    def setUp(self):
        """Membuat file CSV sementara berisi 3 barang."""
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "uji.csv")
        self.svc = InventarisService(self.path)
        self.svc.tambah("B1", "Beras", "Sembako", 60000, 10)
        self.svc.tambah("B2", "Aqua", "Minuman", 4000, 100)
        self.svc.tambah("B3", "Gula", "Sembako", 17000, 5)

    def tearDown(self):
        self.tmp.cleanup()

    def test_total_nilai_args(self):
        """*args: total seluruh data & subset."""
        self.assertEqual(self.svc.total_nilai(), 600000 + 400000 + 85000)
        self.assertEqual(self.svc.total_nilai(self.svc.cari_by_id("B2")), 400000)

    def test_filter_kwargs(self):
        """**kwargs: filter kategori + harga_max."""
        hasil = self.svc.filter(kategori="sembako", harga_max=20000)
        self.assertEqual([b.id_barang for b in hasil], ["B3"])

    def test_cari_keyword(self):
        """Pencarian tidak case-sensitive pada nama/kategori."""
        self.assertEqual(len(self.svc.cari("MINUM")), 1)
        self.assertEqual(self.svc.cari("tidakada"), [])

    def test_urutkan_harga_naik_turun(self):
        """Merge sort naik dan turun."""
        naik = [b.id_barang for b in self.svc.urutkan("harga")]
        turun = [b.id_barang for b in self.svc.urutkan("harga", menurun=True)]
        self.assertEqual(naik, ["B2", "B3", "B1"])
        self.assertEqual(turun, ["B1", "B3", "B2"])

    def test_merge_sort_sama_dengan_bubble_sort(self):
        """Hasil algoritma baru identik dengan versi awal."""
        data = [5, 3, 9, 1, 3, 7]
        self.assertEqual(algorithms.merge_sort(data), algorithms.bubble_sort(data))

    def test_binary_search(self):
        """Binary search pada data terurut."""
        data = [1, 3, 5, 7, 9]
        self.assertEqual(algorithms.binary_search(data, 7), 3)
        self.assertEqual(algorithms.binary_search(data, 4), -1)

    def test_validasi_harga_negatif(self):
        """raise ValueError untuk harga negatif & field kosong."""
        with self.assertRaises(ValueError):
            validasi_barang("B9", "X", "Y", -1, 1)
        with self.assertRaises(ValueError):
            validasi_barang("", "X", "Y", 1, 1)

    def test_id_duplikat(self):
        """ID ganda ditolak."""
        with self.assertRaises(ValueError):
            self.svc.tambah("B1", "Lain", "Lain", 1, 1)

    def test_persistensi_file(self):
        """Data tersimpan permanen dan bisa dimuat ulang."""
        baru = InventarisService(self.path)
        self.assertEqual(len(baru.daftar), 3)

    def test_id_berikutnya(self):
        """ID otomatis melanjutkan nomor terbesar."""
        self.assertEqual(self.svc.id_berikutnya(), "B004")
        kosong = InventarisService(os.path.join(self.tmp.name, "kosong.csv"))
        self.assertEqual(kosong.id_berikutnya(), "B001")

    def test_file_hilang_dan_corrupt(self):
        """FileNotFoundError ditangani; baris corrupt dilewati."""
        path = os.path.join(self.tmp.name, "belum_ada.csv")
        data, rusak = storage.muat_data(path)
        self.assertEqual((data, rusak), ([], 0))
        with open(path, "w", encoding="utf-8") as f:
            f.write("id_barang,nama,kategori,harga,stok\nB1,A,K,abc,1\nB2,B,K,10,2\n")
        data, rusak = storage.muat_data(path)
        self.assertEqual((len(data), rusak), (1, 1))


if __name__ == "__main__":
    unittest.main()
