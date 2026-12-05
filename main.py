"""Entry point aplikasi Inventaris Toko. Jalankan: python main.py"""
import os

from inventaris.services import InventarisService
from inventaris.ui import AplikasiInventaris

BASE = os.path.dirname(os.path.abspath(__file__))


def main():
    """Membuat service data lalu menjalankan UI."""
    service = InventarisService(os.path.join(BASE, "data", "data.csv"))
    AplikasiInventaris(service).mainloop()


if __name__ == "__main__":
    main()

