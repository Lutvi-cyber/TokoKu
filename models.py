"""Modul models: representasi objek data (Class 1)."""
from dataclasses import dataclass, asdict


@dataclass
class Barang:
    """Satu baris data inventaris.

    Attributes:
        id_barang: kode unik barang, contoh "B001".
        nama: nama barang.
        kategori: kategori barang.
        harga: harga satuan (rupiah, >= 0).
        stok: jumlah stok (bilangan bulat >= 0).
    """
    id_barang: str
    nama: str
    kategori: str
    harga: float
    stok: int

    def nilai_stok(self) -> float:
        """Mengembalikan total nilai stok (harga x stok)."""
        return self.harga * self.stok

    def to_dict(self) -> dict:
        """Mengubah objek menjadi dictionary (untuk ditulis ke CSV)."""
        return asdict(self)
