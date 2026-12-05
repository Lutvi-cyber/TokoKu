# 🛒 TokoKu - Inventaris Toko

Aplikasi desktop untuk mengelola inventaris toko, dibangun dengan **Python** dan **Tkinter**. Tampilannya dibuat seperti katalog online shop, lengkap dengan pencarian, filter, pengurutan, dan penyimpanan data permanen.

> Proyek UAS **Pemrograman Terstruktur** (SIF625204) - S1 Sistem Informasi, Semester Ganjil 2026/2027

**Dibuat oleh:** [Nama Lengkap] | **NPM:** [NPM] | **Kelas:** [Kelas]
**Video demo:** [link YouTube]

## ✨ Fitur
- Tampilan **kartu produk** (katalog) dan **tabel**, bisa dialihkan dengan satu klik
- **Pencarian** berdasarkan nama, ID, dan kategori
- **Filter** kategori dan rentang harga
- **Pengurutan** (merge sort buatan sendiri) berdasarkan nama, harga, atau stok
- **CRUD**: tambah, ubah, hapus barang dengan validasi input
- Badge status stok: Tersedia, Stok menipis, Habis
- Data tersimpan permanen di file CSV

## 🚀 Cara Menjalankan
Membutuhkan Python 3.8+ (tanpa library tambahan).

```bash
git clone https://github.com/[username]/inventaris-toko.git
cd inventaris-toko
python main.py
```

Menjalankan unit test:

```bash
python -m unittest discover -v
```

## 📁 Struktur Proyek
| File | Fungsi |
|---|---|
| `main.py` | Entry point aplikasi |
| `inventaris/ui.py` | Antarmuka Tkinter (class `AplikasiInventaris`, `FormBarang`) |
| `inventaris/services.py` | Logika data (class `InventarisService`): CRUD, filter `**kwargs`, total `*args`, cari, urut |
| `inventaris/models.py` | Dataclass `Barang` |
| `inventaris/algorithms.py` | Merge sort, bubble sort, linear search, binary search |
| `inventaris/storage.py` | Baca/tulis CSV dengan `with open()` |
| `inventaris/validasi.py` | Validasi dengan `raise` dan `assert` |
| `tests/test_services.py` | Unit test (11 fungsi uji) |
| `data/data.csv` | Data barang (20 item) |

## 🗂️ Data
File `data/data.csv` dengan kolom `id_barang, nama, kategori, harga, stok`. Berisi 20 barang dalam 6 kategori: Sembako, Makanan Instan, Minuman, Kebersihan, Snack, dan ATK.

## 🔧 Tabel Refactoring
| No | Sebelum | Sesudah | Alasan |
|---|---|---|---|
| 1 | Bubble sort O(n²) | Merge sort O(n log n) dengan `key` lambda dan `reverse` | Lebih cepat dan satu fungsi untuk semua kolom |
| 2 | Pencarian terpisah per kolom | `linear_search(data, kata, *fields)` | Hilangkan duplikasi kode |
| 3 | Logika data di dalam class UI | Dipisah ke `InventarisService` | Bisa diuji tanpa UI |
| 4 | Validasi tersebar | Dipusatkan di `validasi_barang()` | Aturan tunggal |
| 5 | Filter dengan banyak parameter posisional | `filter(**kwargs)` | Parameter opsional fleksibel |

## 📸 Tampilan
![Mode Kartu](screenshots/kartu.png)
![Mode Tabel](screenshots/tabel.png)

## 🧪 Hasil Unit Test
```
Ran 11 tests ... OK
```
