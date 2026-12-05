# Inventaris Toko (UAS Pemrograman Terstruktur - SIF625204)

Aplikasi desktop Python (Tkinter) untuk mengelola inventaris toko.

## Menjalankan
    python main.py                      # jalankan aplikasi
    python -m unittest discover -v      # jalankan unit test (11 test)

Python 3.8+ tanpa library tambahan (tkinter, csv, unittest bawaan).

## Struktur
| Modul | Fungsi |
|---|---|
| main.py | entry point |
| inventaris/ui.py | class FormBarang & AplikasiInventaris (tampilan toko online: kartu produk + tabel) |
| inventaris/services.py | class InventarisService (CRUD, filter **kwargs, total *args, search, sort) |
| inventaris/models.py | dataclass Barang |
| inventaris/algorithms.py | merge sort, bubble sort (versi awal), linear & binary search |
| inventaris/storage.py | baca/tulis CSV dengan `with open()` ('r','w','a') |
| inventaris/validasi.py | raise ValueError & assert |
| tests/test_services.py | unittest |

## Fitur UI
Header pencarian besar, sidebar kategori + filter harga, kartu statistik, katalog kartu produk (responsif, bisa di-scroll) dan mode Tabel (klik header untuk sort, klik ganda untuk ubah), dropdown urutan, dialog form dengan ID otomatis dan pesan error inline, badge status stok (Tersedia / Stok menipis / Habis).

## Data
CSV `data/data.csv`, kolom: `id_barang, nama, kategori, harga, stok` (20 barang, 6 kategori: Sembako, Makanan Instan, Minuman, Kebersihan, Snack, ATK). Perubahan lewat UI otomatis tersimpan.

## Tabel Refactoring
| No | Sebelum | Sesudah | Alasan |
|---|---|---|---|
| 1 | Pengurutan bubble sort O(n^2) | merge sort O(n log n), stabil, dengan parameter `key` lambda & `reverse` | Lebih cepat untuk data besar, satu fungsi untuk semua kolom |
| 2 | Pencarian linear per kolom terpisah (nama, ID, kategori) | `linear_search(data, kata, *fields)` satu fungsi memakai *args; `binary_search` tersedia untuk data terurut | Hilangkan duplikasi, mudah ditambah kolom |
| 3 | Logika data (CRUD, filter, hitung) di dalam class UI | Dipisah ke `InventarisService`, UI hanya memanggil | Bisa diuji tanpa UI, tanggung jawab jelas |
| 4 | Validasi input tersebar di UI | Dipusatkan di `validasi_barang()` | Aturan tunggal, tidak duplikat |
| 5 | Filter dengan banyak parameter posisional | `filter(**kwargs)` | Parameter opsional fleksibel |
