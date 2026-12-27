"""Tampilan desktop Sistem Manajemen Laundry.
Simpan satu folder dengan SistemManajemenLaundry_Kelompok2.py, lalu jalankan:
    python laundry_ui.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from SistemManajemenLaundry_Kelompok2 import (
    SistemLaundry,
    HARGA_LAYANAN,
    DAFTAR_STATUS,
    FILE_DATA,
)
from fitur_pesanan import validasi_nama, validasi_hp, validasi_berat, MAKS_BERAT

TUA, AIR, BUSA, PUTIH, TEKS = "#0B4F6C", "#1496A8", "#E8F6F8", "#FFFFFF", "#123040"
WARNA_STATUS = {
    "Antre": "#FFF1C9",
    "Dicuci": "#CFEBFA",
    "Selesai": "#D5F2DC",
    "Diambil": "#E7E9EC",
}
LAYANAN = {
    f"{nama} (Rp {harga:,}/kg)": (nama, harga) for nama, harga in HARGA_LAYANAN.values()
}


class AplikasiLaundry(tk.Tk):
    def __init__(self):
        super().__init__()
        self.data = SistemLaundry()
        self.id_edit = None  # ID pesanan yang sedang diedit
        self.title("Sistem Manajemen Laundry")
        self.geometry("1100x640")
        self.minsize(980, 560)
        self.configure(bg=BUSA)
        self.atur_gaya()
        self.buat_header()
        isi = ttk.Frame(self, padding=16)
        isi.pack(fill="both", expand=True)
        self.buat_form(isi)
        self.buat_daftar(isi)
        self.segarkan()

    def atur_gaya(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", background=BUSA, foreground=TEKS, font=("Helvetica", 11))
        s.configure("Kartu.TFrame", background=PUTIH)
        s.configure("Kartu.TLabel", background=PUTIH)
        s.configure("Judul.TLabel", background=PUTIH, font=("Helvetica", 15, "bold"))
        s.configure(
            "TButton", background=AIR, foreground=PUTIH, padding=(12, 7), borderwidth=0
        )
        s.map("TButton", background=[("active", TUA)])
        s.configure("Hapus.TButton", background="#B83B4B")
        s.map("Hapus.TButton", background=[("active", "#8E2a37")])
        s.configure("Treeview", rowheight=30, background=PUTIH, fieldbackground=PUTIH)
        s.configure(
            "Treeview.Heading",
            background=TUA,
            foreground=PUTIH,
            font=("Helvetica", 11, "bold"),
            padding=6,
        )
        s.map("Treeview.Heading", background=[("active", TUA)])
        s.map(
            "Treeview", background=[("selected", AIR)], foreground=[("selected", PUTIH)]
        )

    def buat_header(self):
        kepala = tk.Frame(self, bg=TUA, padx=20, pady=14)
        kepala.pack(fill="x")
        tk.Label(
            kepala,
            text="Laundry Kelompok 2",
            bg=TUA,
            fg=PUTIH,
            font=("Helvetica", 20, "bold"),
        ).pack(side="left")
        self.angka = {}
        for nama in ("Omzet", "Selesai", "Diproses", "Total pesanan"):
            kotak = tk.Frame(kepala, bg=TUA, padx=14)
            kotak.pack(side="right")
            self.angka[nama] = tk.Label(
                kotak, bg=TUA, fg=PUTIH, font=("Helvetica", 17, "bold")
            )
            self.angka[nama].pack()
            tk.Label(kotak, text=nama, bg=TUA, fg="#A9DCE5").pack()

    def buat_form(self, induk):
        f = ttk.Frame(induk, style="Kartu.TFrame", padding=18)
        f.pack(side="left", fill="y", padx=(0, 16))
        ttk.Label(f, text="Pesanan baru", style="Judul.TLabel").pack(anchor="w")

        def isian(label, widget):
            ttk.Label(f, text=label, style="Kartu.TLabel").pack(
                anchor="w", pady=(12, 3)
            )
            widget.pack(fill="x", ipady=3)
            return widget

        self.nama = isian("Nama pelanggan", ttk.Entry(f, width=30))
        self.hp = isian("No. WhatsApp", ttk.Entry(f))
        self.layanan = isian(
            "Layanan", ttk.Combobox(f, values=list(LAYANAN), state="readonly")
        )
        self.layanan.current(0)
        self.berat = isian("Berat (kg)", ttk.Entry(f))
        self.total = ttk.Label(f, text="Total: Rp 0", style="Judul.TLabel")
        self.total.pack(anchor="w", pady=16)
        self.tombol_simpan = ttk.Button(f, text="Simpan pesanan", command=self.tambah)
        self.tombol_simpan.pack(fill="x")
        ttk.Button(f, text="Batal / kosongkan", command=self.reset_form).pack(
            fill="x", pady=(8, 0)
        )
        self.berat.bind("<KeyRelease>", self.hitung)
        self.layanan.bind("<<ComboboxSelected>>", self.hitung)
        self.berat.bind("<Return>", lambda e: self.tambah())

    def buat_daftar(self, induk):
        kanan = ttk.Frame(induk)
        kanan.pack(side="left", fill="both", expand=True)

        atas = ttk.Frame(kanan)
        atas.pack(fill="x", pady=(0, 10))
        ttk.Label(atas, text="Cari ID / nama").pack(side="left")
        self.cari = tk.StringVar()
        ttk.Entry(atas, textvariable=self.cari).pack(side="left", padx=8, ipady=3)
        self.tampil = ttk.Combobox(
            atas,
            values=["Pesanan aktif", "Riwayat diambil"],
            state="readonly",
            width=18,
        )
        self.tampil.current(0)
        self.tampil.pack(side="right")
        self.cari.trace_add("write", lambda *a: self.segarkan())
        self.tampil.bind("<<ComboboxSelected>>", lambda e: self.segarkan())

        bawah = ttk.Frame(kanan)
        bawah.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Label(bawah, text="Ubah status jadi").pack(side="left")
        for status in DAFTAR_STATUS:
            ttk.Button(
                bawah, text=status, command=lambda s=status: self.ubah_status(s)
            ).pack(side="left", padx=(8, 0))
        ttk.Button(bawah, text="Hapus", style="Hapus.TButton", command=self.hapus).pack(
            side="right"
        )
        ttk.Button(bawah, text="Edit", command=self.edit).pack(side="right", padx=8)

        kolom = {
            "ID": 80,
            "Tanggal": 125,
            "Nama": 120,
            "Layanan": 120,
            "Berat": 60,
            "Total": 95,
            "Status": 75,
        }
        self.tabel = ttk.Treeview(
            kanan, columns=list(kolom), show="headings", selectmode="browse"
        )
        for nama, lebar in kolom.items():
            self.tabel.heading(nama, text=nama)
            self.tabel.column(nama, width=lebar, minwidth=50)
        for status, warna in WARNA_STATUS.items():
            self.tabel.tag_configure(status, background=warna)
        geser = ttk.Scrollbar(kanan, command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=geser.set)
        geser.pack(side="right", fill="y")
        self.tabel.pack(fill="both", expand=True)

    def baca_berat(self):
        return validasi_berat(self.berat.get())

    def hitung(self, event=None):
        berat = self.baca_berat() or 0
        harga = LAYANAN[self.layanan.get()][1]
        self.total.config(text=f"Total: Rp {int(berat * harga):,}")

    def tambah(self):
        nama = validasi_nama(self.nama.get())
        hp = validasi_hp(self.hp.get().strip())
        berat = self.baca_berat()
        salah = []
        if nama is None:
            salah.append("Nama minimal 2 huruf, tanpa angka.")
        if hp is None:
            salah.append("No. WhatsApp tidak valid. Contoh: 081234567890")
        if berat is None:
            salah.append(f"Berat harus angka, lebih dari 0, maksimal {MAKS_BERAT} kg.")
        if salah:
            messagebox.showwarning("Data belum benar", "\n".join(salah))
            return
        layanan, harga = LAYANAN[self.layanan.get()]
        if self.id_edit:
            self.simpan_edit(nama, hp, layanan, berat, int(berat * harga))
            return
        pesanan = {
            "id": self.data.buat_id(),
            "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "nama": nama,
            "no_hp": hp,
            "layanan": layanan,
            "berat": berat,
            "total": int(berat * harga),
            "status": "Antre",
        }
        self.data.pesanan.append(pesanan)
        self.data.simpan_data()
        self.reset_form()
        self.tampil.current(0)
        self.segarkan()
        messagebox.showinfo(
            "Struk pesanan",
            (
                f"ID: {pesanan['id']}\nPelanggan: {nama}\n"
                f"Layanan: {layanan} ({berat} kg)\n"
                f"Total: Rp {pesanan['total']:,}\nStatus: Antre"
            ),
        )

    def reset_form(self):
        self.id_edit = None
        for kotak in (self.nama, self.hp, self.berat):
            kotak.delete(0, "end")
        self.layanan.current(0)
        self.tombol_simpan.config(text="Simpan pesanan")
        self.hitung()

    def edit(self):
        p = self.terpilih()
        if p is None:
            return
        if p["status"] != "Antre":
            messagebox.showinfo("Edit", "Hanya pesanan berstatus Antre yang bisa diedit.")
            return
        self.reset_form()
        self.id_edit = p["id"]
        self.nama.insert(0, p["nama"])
        self.hp.insert(0, p["no_hp"])
        self.berat.insert(0, str(p["berat"]))
        self.layanan.set(next(k for k, v in LAYANAN.items() if v[0] == p["layanan"]))
        self.tombol_simpan.config(text=f"Simpan perubahan {p['id']}")
        self.hitung()

    def simpan_edit(self, nama, hp, layanan, berat, total):
        p = self.data.cari_id(self.id_edit)
        if p is None or p["status"] != "Antre":
            messagebox.showwarning("Edit gagal", "Pesanan sudah diproses.")
        else:
            p.update(nama=nama, no_hp=hp, layanan=layanan, berat=berat, total=total)
            self.data.simpan_data()
            messagebox.showinfo("Berhasil", f"Pesanan {p['id']} diperbarui.")
        self.reset_form()
        self.segarkan()

    def terpilih(self):
        if self.tampil.current() == 1:
            messagebox.showinfo("Riwayat", "Data riwayat hanya bisa dilihat.")
            return None
        pilih = self.tabel.selection()
        if not pilih:
            messagebox.showinfo(
                "Pilih pesanan", "Klik salah satu pesanan di tabel dulu."
            )
            return None
        return self.data.cari_id(pilih[0])

    def ubah_status(self, status):
        p = self.terpilih()
        if p is None:
            return
        if status == "Diambil" and not messagebox.askyesno(
            "Pesanan diambil", f"Pindahkan pesanan {p['nama']} ke riwayat?"
        ):
            return
        p["status"] = status
        self.data.simpan_file(FILE_DATA, self.data.pesanan)
        self.data.arsipkan_yang_diambil()
        self.segarkan()

    def hapus(self):
        p = self.terpilih()
        if p and messagebox.askyesno(
            "Hapus pesanan", f"Hapus permanen pesanan {p['nama']}?"
        ):
            self.data.pesanan.remove(p)
            self.data.simpan_data()
            self.segarkan()

    def segarkan(self):
        sumber = self.data.riwayat if self.tampil.current() == 1 else self.data.pesanan
        kata = self.cari.get().strip().lower()
        self.tabel.delete(*self.tabel.get_children())
        for p in sumber:
            if kata in p["id"].lower() or kata in p["nama"].lower():
                self.tabel.insert(
                    "",
                    "end",
                    iid=p["id"],
                    tags=(p["status"],),
                    values=(
                        p["id"],
                        p["tanggal"],
                        p["nama"],
                        p["layanan"],
                        f"{p['berat']} kg",
                        f"Rp {p['total']:,}",
                        p["status"],
                    ),
                )
        semua = self.data.pesanan + self.data.riwayat
        selesai = sum(p["status"] in ("Selesai", "Diambil") for p in semua)
        self.angka["Total pesanan"].config(text=len(semua))
        self.angka["Diproses"].config(text=len(semua) - selesai)
        self.angka["Selesai"].config(text=selesai)
        self.angka["Omzet"].config(text=f"Rp {sum(p['total'] for p in semua):,}")


if __name__ == "__main__":
    AplikasiLaundry().mainloop()
