"""Modul ui: antarmuka bergaya toko online (Tkinter).

Berisi tiga class:
    FormBarang          -> dialog tambah/ubah barang.
    AplikasiInventaris  -> jendela utama (header, sidebar, kartu produk, tabel).
Tampilan dapat dialihkan antara mode Kartu (katalog) dan mode Tabel (Treeview).
"""
import tkinter as tk
from tkinter import ttk, messagebox

from .services import InventarisService

# ---------- Tema warna & konstanta ----------
PRIMARY = "#4F46E5"      # indigo (header, tombol utama)
PRIMARY_DARK = "#4338CA"
BG = "#F3F4F6"           # latar halaman
CARD = "#FFFFFF"
TEXT = "#111827"
MUTED = "#6B7280"
BORDER = "#E5E7EB"
PRICE = "#EA580C"        # oranye untuk harga
OK, WARN, DANGER = "#16A34A", "#D97706", "#DC2626"
PALET = ["#6366F1", "#EC4899", "#14B8A6", "#F59E0B", "#8B5CF6", "#0EA5E9", "#EF4444"]
FONT = "Segoe UI"
BATAS_MENIPIS = 10
CARD_W, CARD_H, GAP = 200, 250, 14
PLACEHOLDER = "Cari nama, ID, atau kategori barang..."

# Opsi pengurutan: label -> (kolom, menurun)
OPSI_URUT = {
    "Nama A-Z": ("nama", False), "Nama Z-A": ("nama", True),
    "Harga Termurah": ("harga", False), "Harga Termahal": ("harga", True),
    "Stok Terbanyak": ("stok", True), "Stok Tersedikit": ("stok", False),
}


def rupiah(angka):
    """Format angka menjadi 'Rp 1.000.000'."""
    return "Rp " + f"{angka:,.0f}".replace(",", ".")


def warna_kategori(kategori):
    """Warna tetap untuk tiap kategori (deterministik, tidak memakai hash())."""
    return PALET[sum(ord(c) for c in kategori) % len(PALET)]


def status_stok(stok):
    """Mengembalikan (teks, warna) badge sesuai jumlah stok."""
    if stok == 0:
        return "Habis", DANGER
    if stok <= BATAS_MENIPIS:
        return "Stok menipis", WARN
    return "Tersedia", OK


def tombol(parent, teks, perintah, bg=PRIMARY, fg="white", hover=PRIMARY_DARK,
           padx=14, pady=6, font_size=10):
    """Membuat tombol datar (Label yang bisa diklik) dengan efek hover."""
    lbl = tk.Label(parent, text=teks, bg=bg, fg=fg, cursor="hand2",
                   font=(FONT, font_size, "bold"), padx=padx, pady=pady)
    lbl.bind("<Button-1>", lambda e: perintah())
    lbl.bind("<Enter>", lambda e: lbl.config(bg=hover))
    lbl.bind("<Leave>", lambda e: lbl.config(bg=bg))
    return lbl


class FormBarang(tk.Toplevel):
    """Dialog modal untuk menambah atau mengubah satu barang."""

    def __init__(self, parent, service: InventarisService, barang=None, selesai=None):
        super().__init__(parent)
        self.service, self.barang, self.selesai = service, barang, selesai
        self.title("Ubah Barang" if barang else "Tambah Barang")
        self.configure(bg=CARD, padx=24, pady=20)
        self.resizable(False, False)
        self.transient(parent)

        tk.Label(self, text=self.title(), bg=CARD, fg=TEXT,
                 font=(FONT, 15, "bold")).grid(row=0, column=0, columnspan=2,
                                               sticky="w", pady=(0, 12))
        self.var = {k: tk.StringVar() for k in ("id", "nama", "kategori", "harga", "stok")}
        if barang:
            for k, v in (("id", barang.id_barang), ("nama", barang.nama),
                         ("kategori", barang.kategori), ("harga", int(barang.harga)),
                         ("stok", barang.stok)):
                self.var[k].set(v)
        else:
            self.var["id"].set(service.id_berikutnya())
            self.var["stok"].set("0")

        label = {"id": "ID Barang", "nama": "Nama Barang", "kategori": "Kategori",
                 "harga": "Harga (Rp)", "stok": "Stok"}
        self.widgets = {}
        for i, k in enumerate(label, start=1):
            tk.Label(self, text=label[k], bg=CARD, fg=MUTED,
                     font=(FONT, 9)).grid(row=i * 2 - 1, column=0, columnspan=2,
                                          sticky="w", pady=(6, 0))
            if k == "kategori":
                w = ttk.Combobox(self, textvariable=self.var[k], width=32,
                                 values=service.kategori_unik())
            else:
                w = ttk.Entry(self, textvariable=self.var[k], width=35,
                              state="readonly" if k == "id" else "normal")
            w.grid(row=i * 2, column=0, columnspan=2, sticky="ew", ipady=3)
            self.widgets[k] = w

        self.lbl_error = tk.Label(self, text="", bg=CARD, fg=DANGER,
                                  font=(FONT, 9), wraplength=300, justify="left")
        self.lbl_error.grid(row=11, column=0, columnspan=2, sticky="w", pady=(8, 0))
        frame_btn = tk.Frame(self, bg=CARD)
        frame_btn.grid(row=12, column=0, columnspan=2, sticky="e", pady=(10, 0))
        tombol(frame_btn, "Batal", self.destroy, bg="#E5E7EB", fg=TEXT,
               hover="#D1D5DB").pack(side="left", padx=6)
        tombol(frame_btn, "Simpan", self.simpan).pack(side="left")

        self.bind("<Return>", lambda e: self.simpan())
        self.bind("<Escape>", lambda e: self.destroy())
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 3
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        self.grab_set()
        self.widgets["nama"].focus_set()

    def simpan(self):
        """Validasi lewat service; tampilkan error di dalam dialog (tanpa popup)."""
        v = {k: x.get() for k, x in self.var.items()}
        try:
            if self.barang:
                self.service.ubah(v["id"], v["nama"], v["kategori"], v["harga"], v["stok"])
            else:
                self.service.tambah(v["id"], v["nama"], v["kategori"], v["harga"], v["stok"])
        except (ValueError, AssertionError) as err:
            self.lbl_error.config(text=str(err))
            return
        self.destroy()
        if self.selesai:
            self.selesai(f"Barang '{v['nama'].strip()}' berhasil disimpan.")


class AplikasiInventaris(tk.Tk):
    """Jendela utama: header pencarian, sidebar filter, katalog kartu & tabel."""

    def __init__(self, service: InventarisService):
        super().__init__()
        self.title("TokoKu - Inventaris Toko")
        self.geometry("1200x740")
        self.minsize(960, 600)
        self.configure(bg=BG)
        self.service = service
        self.kategori_aktif = "Semua"
        self.sort_kolom, self.sort_turun = "nama", False
        self.mode = tk.StringVar(value="kartu")
        self.var_cari = tk.StringVar()
        self.var_min, self.var_max = tk.StringVar(), tk.StringVar()
        self.var_urut = tk.StringVar(value="Nama A-Z")
        self.var_status = tk.StringVar()
        self._kolom_kartu = 0

        self._gaya()
        self._bangun_header()
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)
        self._bangun_sidebar(body)
        self._bangun_konten(body)
        tk.Label(self, textvariable=self.var_status, bg=CARD, fg=MUTED, anchor="w",
                 font=(FONT, 9), padx=12, pady=5).pack(fill="x", side="bottom")

        self.bind_all("<MouseWheel>", self._roda)
        self.bind_all("<Button-4>", self._roda)
        self.bind_all("<Button-5>", self._roda)
        self.refresh()
        if service.baris_rusak:
            messagebox.showwarning(
                "Data Corrupt",
                f"{service.baris_rusak} baris data rusak dilewati saat memuat.")

    # ---------- Pembangunan tampilan ----------
    def _gaya(self):
        """Mengatur tema ttk (Treeview, Combobox, Scrollbar)."""
        st = ttk.Style(self)
        try:
            st.theme_use("clam")
        except tk.TclError:
            pass
        st.configure("Treeview", rowheight=32, font=(FONT, 10), background=CARD,
                     fieldbackground=CARD, borderwidth=0)
        st.configure("Treeview.Heading", font=(FONT, 10, "bold"),
                     background="#EEF2FF", foreground=PRIMARY, padding=8,
                     borderwidth=0)
        st.map("Treeview", background=[("selected", "#C7D2FE")],
               foreground=[("selected", TEXT)])
        st.configure("TCombobox", padding=4)

    def _bangun_header(self):
        """Header: logo + kolom pencarian besar."""
        h = tk.Frame(self, bg=PRIMARY, padx=20, pady=12)
        h.pack(fill="x")
        logo = tk.Frame(h, bg=PRIMARY)
        logo.pack(side="left")
        tk.Label(logo, text="TokoKu", bg=PRIMARY, fg="white",
                 font=(FONT, 20, "bold")).pack(anchor="w")
        tk.Label(logo, text="Manajemen Inventaris Toko", bg=PRIMARY, fg="#C7D2FE",
                 font=(FONT, 9)).pack(anchor="w")

        kotak = tk.Frame(h, bg="white", padx=10, pady=2)
        kotak.pack(side="left", fill="x", expand=True, padx=(30, 0), ipady=6)
        self.entry_cari = tk.Entry(kotak, textvariable=self.var_cari, relief="flat",
                                   font=(FONT, 12), fg=MUTED, bg="white",
                                   insertbackground=TEXT)
        self.entry_cari.pack(side="left", fill="x", expand=True, padx=8)
        self.var_cari.set(PLACEHOLDER)
        self.entry_cari.bind("<FocusIn>", self._fokus_cari)
        self.entry_cari.bind("<FocusOut>", self._lepas_cari)
        self.var_cari.trace_add("write", lambda *_: self.refresh())

    def _fokus_cari(self, _e):
        if self.var_cari.get() == PLACEHOLDER:
            self.var_cari.set("")
            self.entry_cari.config(fg=TEXT)

    def _lepas_cari(self, _e):
        if not self.var_cari.get().strip():
            self.var_cari.set(PLACEHOLDER)
            self.entry_cari.config(fg=MUTED)

    def _kata_kunci(self):
        """Kata kunci pencarian (placeholder dianggap kosong)."""
        k = self.var_cari.get()
        return "" if k == PLACEHOLDER else k.strip()

    def _bangun_sidebar(self, parent):
        """Sidebar: daftar kategori + filter rentang harga."""
        sb = tk.Frame(parent, bg=CARD, width=230, padx=16, pady=16)
        sb.pack(side="left", fill="y", padx=(14, 0), pady=14)
        sb.pack_propagate(False)
        tk.Label(sb, text="Kategori", bg=CARD, fg=TEXT,
                 font=(FONT, 12, "bold")).pack(anchor="w")
        self.frame_kategori = tk.Frame(sb, bg=CARD)
        self.frame_kategori.pack(fill="x", pady=(6, 14))

        tk.Label(sb, text="Rentang Harga", bg=CARD, fg=TEXT,
                 font=(FONT, 12, "bold")).pack(anchor="w")
        for teks, var in (("Harga minimum", self.var_min), ("Harga maksimum", self.var_max)):
            tk.Label(sb, text=teks, bg=CARD, fg=MUTED, font=(FONT, 9)).pack(
                anchor="w", pady=(8, 0))
            ttk.Entry(sb, textvariable=var).pack(fill="x", ipady=3)
        tombol(sb, "Terapkan Filter", self.refresh).pack(fill="x", pady=(12, 4))
        tombol(sb, "Reset Filter", self.reset_filter, bg="#E5E7EB", fg=TEXT,
               hover="#D1D5DB").pack(fill="x")

    def _bangun_konten(self, parent):
        """Area utama: kartu statistik, toolbar, katalog kartu, dan tabel."""
        main = tk.Frame(parent, bg=BG)
        main.pack(side="left", fill="both", expand=True, padx=14, pady=14)

        self.frame_stat = tk.Frame(main, bg=BG)
        self.frame_stat.pack(fill="x")
        self.lbl_stat = []
        for i in range(4):
            f = tk.Frame(self.frame_stat, bg=CARD, padx=14, pady=10,
                         highlightthickness=1, highlightbackground=BORDER)
            f.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 10, 0))
            self.frame_stat.columnconfigure(i, weight=1)
            judul = tk.Label(f, bg=CARD, fg=MUTED, font=(FONT, 9))
            nilai = tk.Label(f, bg=CARD, fg=TEXT, font=(FONT, 16, "bold"))
            judul.pack(anchor="w"); nilai.pack(anchor="w")
            self.lbl_stat.append((judul, nilai))

        bar = tk.Frame(main, bg=BG)
        bar.pack(fill="x", pady=12)
        tombol(bar, "+ Tambah Barang", self.tambah, bg=OK, hover="#15803D").pack(side="left")
        self.btn_kartu = tombol(bar, "Kartu", lambda: self.set_mode("kartu"), padx=12)
        self.btn_tabel = tombol(bar, "Tabel", lambda: self.set_mode("tabel"), padx=12)
        self.btn_tabel.pack(side="right"); self.btn_kartu.pack(side="right", padx=4)
        cb = ttk.Combobox(bar, textvariable=self.var_urut, values=list(OPSI_URUT),
                          state="readonly", width=16)
        cb.pack(side="right", padx=(0, 10))
        cb.bind("<<ComboboxSelected>>", self._ganti_urut)
        tk.Label(bar, text="Urutkan:", bg=BG, fg=MUTED,
                 font=(FONT, 10)).pack(side="right", padx=(0, 4))

        self.area = tk.Frame(main, bg=BG)
        self.area.pack(fill="both", expand=True)
        # --- mode kartu (canvas + scrollbar) ---
        self.frame_kartu = tk.Frame(self.area, bg=BG)
        self.canvas = tk.Canvas(self.frame_kartu, bg=BG, highlightthickness=0)
        sc = ttk.Scrollbar(self.frame_kartu, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=sc.set)
        sc.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.grid_kartu = tk.Frame(self.canvas, bg=BG)
        self.win = self.canvas.create_window((0, 0), window=self.grid_kartu, anchor="nw")
        self.grid_kartu.bind("<Configure>", lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._ubah_ukuran)
        # --- mode tabel (Treeview) ---
        self.frame_tabel = tk.Frame(self.area, bg=CARD)
        kolom = (("id_barang", "ID", 80, "w"), ("nama", "Nama Barang", 260, "w"),
                 ("kategori", "Kategori", 140, "w"), ("harga", "Harga", 130, "e"),
                 ("stok", "Stok", 70, "e"), ("status", "Status", 110, "w"))
        self.tree = ttk.Treeview(self.frame_tabel, columns=[k[0] for k in kolom],
                                 show="headings", selectmode="browse")
        for kode, judul, lebar, a in kolom:
            if kode != "status":
                self.tree.heading(kode, text=judul, command=lambda c=kode: self.urut_header(c))
            else:
                self.tree.heading(kode, text=judul)
            self.tree.column(kode, width=lebar, anchor=a)
        sc2 = ttk.Scrollbar(self.frame_tabel, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sc2.set)
        sc2.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self.ubah_terpilih())
        self.tree.bind("<Delete>", lambda e: self.hapus_terpilih())
        self.tree.tag_configure("ganjil", background="#F9FAFB")

    # ---------- Data & render ----------
    def _data_tampil(self):
        """Terapkan filter (kwargs) -> pencarian -> pengurutan."""
        try:
            hmin = float(self.var_min.get()) if self.var_min.get().strip() else None
            hmax = float(self.var_max.get()) if self.var_max.get().strip() else None
        except ValueError:
            hmin = hmax = None
        kat = None if self.kategori_aktif == "Semua" else self.kategori_aktif
        data = self.service.filter(kategori=kat, harga_min=hmin, harga_max=hmax)
        if self._kata_kunci():
            data = self.service.cari(self._kata_kunci(), data)
        return self.service.urutkan(self.sort_kolom, self.sort_turun, data)

    def refresh(self):
        """Render ulang seluruh tampilan sesuai filter, pencarian, dan urutan."""
        data = self._data_tampil()
        self._render_kategori()
        self._render_statistik(data)
        if self.mode.get() == "kartu":
            self.frame_tabel.pack_forget()
            self.frame_kartu.pack(fill="both", expand=True)
            self._render_kartu(data)
        else:
            self.frame_kartu.pack_forget()
            self.frame_tabel.pack(fill="both", expand=True)
            self._render_tabel(data)
        for b, aktif in ((self.btn_kartu, "kartu"), (self.btn_tabel, "tabel")):
            b.config(bg=PRIMARY if self.mode.get() == aktif else "#9CA3AF")
        self.var_status.set(f"Menampilkan {len(data)} dari {len(self.service.daftar)} barang")

    def _render_kategori(self):
        """Daftar kategori di sidebar (klik untuk memfilter)."""
        for w in self.frame_kategori.winfo_children():
            w.destroy()
        semua = {"Semua": len(self.service.daftar)}
        for k in self.service.kategori_unik():
            semua[k] = len(self.service.filter(kategori=k))
        if self.kategori_aktif not in semua:
            self.kategori_aktif = "Semua"
        for nama, jml in semua.items():
            aktif = nama == self.kategori_aktif
            lbl = tk.Label(self.frame_kategori, text=f"{nama}  ({jml})", anchor="w",
                           bg="#EEF2FF" if aktif else CARD,
                           fg=PRIMARY if aktif else TEXT, cursor="hand2",
                           font=(FONT, 10, "bold" if aktif else "normal"),
                           padx=8, pady=5)
            lbl.pack(fill="x", pady=1)
            lbl.bind("<Button-1>", lambda e, n=nama: self._pilih_kategori(n))

    def _pilih_kategori(self, nama):
        self.kategori_aktif = nama
        self.refresh()

    def _render_statistik(self, data):
        """Empat kartu ringkasan di atas katalog."""
        menipis = sum(1 for b in self.service.daftar if b.stok <= BATAS_MENIPIS)
        isi = [("Barang Ditampilkan", str(len(data)), TEXT),
               ("Total Nilai Stok (tampil)", rupiah(self.service.total_nilai(*data)), PRIMARY),
               ("Stok Menipis / Habis", str(menipis), WARN if menipis else OK),
               ("Jumlah Kategori", str(len(self.service.kategori_unik())), TEXT)]
        for (judul, nilai), (j, n, warna) in zip(self.lbl_stat, isi):
            judul.config(text=j); nilai.config(text=n, fg=warna)

    def _render_kartu(self, data):
        """Menggambar grid kartu produk responsif."""
        for w in self.grid_kartu.winfo_children():
            w.destroy()
        lebar = max(self.canvas.winfo_width(), CARD_W + GAP)
        kolom = max(1, lebar // (CARD_W + GAP))
        self._kolom_kartu = kolom
        if not data:
            tk.Label(self.grid_kartu, text="Barang tidak ditemukan.\nCoba ubah kata kunci atau filter.",
                     bg=BG, fg=MUTED, font=(FONT, 12), pady=60).grid(row=0, column=0)
            return
        for i, b in enumerate(data):
            self._kartu(b).grid(row=i // kolom, column=i % kolom,
                                padx=(0, GAP), pady=(0, GAP), sticky="n")
        self.canvas.yview_moveto(0)

    def _kartu(self, b):
        """Membuat satu kartu produk."""
        warna = warna_kategori(b.kategori)
        k = tk.Frame(self.grid_kartu, bg=CARD, width=CARD_W, height=CARD_H,
                     highlightthickness=1, highlightbackground=BORDER)
        k.pack_propagate(False)
        gambar = tk.Frame(k, bg=warna, height=84)
        gambar.pack(fill="x"); gambar.pack_propagate(False)
        tk.Label(gambar, text=b.nama[0].upper(), bg=warna, fg="white",
                 font=(FONT, 34, "bold")).pack(expand=True)
        tk.Label(k, text=b.kategori.upper(), bg=CARD, fg=warna, anchor="w",
                 font=(FONT, 8, "bold"), padx=10).pack(fill="x", pady=(8, 0))
        tk.Label(k, text=b.nama, bg=CARD, fg=TEXT, anchor="w", justify="left",
                 wraplength=CARD_W - 20, font=(FONT, 11, "bold"), padx=10).pack(fill="x")
        tk.Label(k, text=rupiah(b.harga), bg=CARD, fg=PRICE, anchor="w",
                 font=(FONT, 13, "bold"), padx=10).pack(fill="x", pady=(2, 0))
        teks, wr = status_stok(b.stok)
        tk.Label(k, text=f"\u25CF {teks}  |  Stok {b.stok}", bg=CARD, fg=wr, anchor="w",
                 font=(FONT, 9), padx=10).pack(fill="x")
        aksi = tk.Frame(k, bg=CARD, padx=10)
        aksi.pack(side="bottom", fill="x", pady=8)
        tombol(aksi, "Ubah", lambda x=b: self.ubah(x), bg="#EEF2FF", fg=PRIMARY,
               hover="#C7D2FE", pady=3, font_size=9).pack(side="left", expand=True,
                                                          fill="x", padx=(0, 4))
        tombol(aksi, "Hapus", lambda x=b: self.hapus(x), bg="#FEE2E2", fg=DANGER,
               hover="#FECACA", pady=3, font_size=9).pack(side="left", expand=True, fill="x")
        for w in (k,):
            w.bind("<Enter>", lambda e, f=k: f.config(highlightbackground=PRIMARY))
            w.bind("<Leave>", lambda e, f=k: f.config(highlightbackground=BORDER))
        return k

    def _render_tabel(self, data):
        """Mengisi Treeview (mode tabel)."""
        self.tree.delete(*self.tree.get_children())
        for i, b in enumerate(data):
            self.tree.insert("", "end", iid=b.id_barang, tags=("ganjil",) if i % 2 else (),
                             values=(b.id_barang, b.nama, b.kategori, rupiah(b.harga),
                                     b.stok, status_stok(b.stok)[0]))

    # ---------- Event ----------
    def _ubah_ukuran(self, event):
        """Menyesuaikan lebar grid dan jumlah kolom kartu saat jendela diubah."""
        self.canvas.itemconfigure(self.win, width=event.width)
        kolom = max(1, event.width // (CARD_W + GAP))
        if kolom != self._kolom_kartu and self.mode.get() == "kartu":
            self.refresh()

    def _roda(self, event):
        """Scroll dengan roda mouse (Windows/macOS/Linux)."""
        if self.mode.get() != "kartu":
            return
        if getattr(event, "num", 0) == 4:
            arah = -1
        elif getattr(event, "num", 0) == 5:
            arah = 1
        else:
            arah = -1 if event.delta > 0 else 1
        self.canvas.yview_scroll(arah, "units")

    def set_mode(self, mode):
        """Beralih antara tampilan kartu dan tabel."""
        self.mode.set(mode)
        self.refresh()

    def _ganti_urut(self, _e=None):
        self.sort_kolom, self.sort_turun = OPSI_URUT[self.var_urut.get()]
        self.refresh()

    def urut_header(self, kolom):
        """Klik header tabel: urut naik/turun bergantian."""
        self.sort_turun = (not self.sort_turun) if self.sort_kolom == kolom else False
        self.sort_kolom = kolom
        self.var_urut.set("")
        self.refresh()

    def reset_filter(self):
        """Mengembalikan semua filter ke kondisi awal."""
        self.var_min.set(""); self.var_max.set("")
        self.kategori_aktif = "Semua"
        self.var_cari.set(PLACEHOLDER)
        self.entry_cari.config(fg=MUTED)
        self.refresh()

    # ---------- Aksi CRUD ----------
    def _selesai(self, pesan):
        self.refresh()
        self.var_status.set(pesan)

    def tambah(self):
        FormBarang(self, self.service, None, self._selesai)

    def ubah(self, barang):
        FormBarang(self, self.service, barang, self._selesai)

    def hapus(self, barang):
        if messagebox.askyesno("Konfirmasi Hapus",
                               f"Hapus '{barang.nama}' dari inventaris?"):
            try:
                self.service.hapus(barang.id_barang)
            except ValueError as err:
                messagebox.showerror("Gagal", str(err))
                return
            self._selesai(f"Barang '{barang.nama}' dihapus.")

    def ubah_terpilih(self):
        sel = self.tree.selection()
        if sel:
            self.ubah(self.service.cari_by_id(sel[0]))

    def hapus_terpilih(self):
        sel = self.tree.selection()
        if sel:
            self.hapus(self.service.cari_by_id(sel[0]))
