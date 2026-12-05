"""Modul validasi: pemeriksaan input dengan raise dan assert."""


def validasi_barang(id_barang, nama, kategori, harga, stok):
    """Memvalidasi seluruh field barang dan mengembalikan tuple bersih
    (id, nama, kategori, harga:float, stok:int).

    Raises:
        ValueError: jika field kosong, harga negatif, atau stok tidak valid.
    """
    # Field wajib diisi -> raise ValueError
    for label, nilai in (("ID", id_barang), ("Nama", nama), ("Kategori", kategori)):
        if nilai is None or not str(nilai).strip():
            raise ValueError(f"Field {label} wajib diisi.")

    try:
        harga = float(harga)
    except (TypeError, ValueError):
        raise ValueError("Harga harus berupa angka.")
    try:
        stok = int(stok)
    except (TypeError, ValueError):
        raise ValueError("Stok harus berupa bilangan bulat.")

    if harga < 0:
        raise ValueError("Harga tidak boleh negatif.")
    # assert sebagai pemeriksaan batas terakhir
    assert stok >= 0, "Stok tidak boleh negatif."
    return str(id_barang).strip(), str(nama).strip(), str(kategori).strip(), harga, stok
