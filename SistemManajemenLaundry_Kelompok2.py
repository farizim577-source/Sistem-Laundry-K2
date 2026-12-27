import json
import os
from datetime import datetime

import fitur_pesanan

FILE_DATA = "data_laundry.json"        # pesanan yang masih aktif
FILE_RIWAYAT = "riwayat_laundry.json"  # pesanan yang sudah diambil

# Daftar harga layanan per kg (dalam Rupiah)
HARGA_LAYANAN = {
    "1": ("Cuci Kering", 6000),
    "2": ("Cuci Setrika", 8000),
    "3": ("Setrika Saja", 5000),
    "4": ("Express (1 Hari)", 12000),
}

DAFTAR_STATUS = ["Antre", "Dicuci", "Selesai", "Diambil"]


class SistemLaundry:
    def __init__(self):
        self.pesanan = self.muat_file(FILE_DATA)
        self.riwayat = self.muat_file(FILE_RIWAYAT)
        self.arsipkan_yang_diambil()

    def muat_file(self, nama_file):
        """Memuat data dari file JSON jika ada."""
        if os.path.exists(nama_file):
            with open(nama_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def simpan_file(self, nama_file, data):
        """Menyimpan data ke file JSON."""
        with open(nama_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def simpan_data(self):
        self.simpan_file(FILE_DATA, self.pesanan)

    def arsipkan_yang_diambil(self):
        """Memindahkan pesanan berstatus 'Diambil' dari data aktif ke riwayat."""
        diambil = [p for p in self.pesanan if p["status"] == "Diambil"]
        if not diambil:
            return
        self.riwayat.extend(diambil)
        self.pesanan = [p for p in self.pesanan if p["status"] != "Diambil"]
        self.simpan_file(FILE_RIWAYAT, self.riwayat)
        self.simpan_data()

    def buat_id(self):
        """ID baru = nomor terbesar (aktif + riwayat) + 1, agar tidak terpakai ulang."""
        nomor = [int(p["id"].split("-")[1]) for p in self.pesanan + self.riwayat]
        return f"LND-{max(nomor, default=0) + 1:03d}"

    def cari_id(self, id_cari):
        for p in self.pesanan:
            if p["id"] == id_cari:
                return p
        return None

    def tambah_pesanan(self):
        print("\n=== TAMBAH PESANAN BARU ===")
        nama = input("Nama Pelanggan : ").strip()
        if not nama:
            print("[!] Nama tidak boleh kosong.")
            return

        no_hp = input("No. WhatsApp   : ").strip()

        print("\nPilih Jenis Layanan:")
        for kode, (layanan, harga) in HARGA_LAYANAN.items():
            print(f"  {kode}. {layanan:<18} - Rp {harga:,}/kg")

        pilihan = input("Pilih (1-4)    : ").strip()
        if pilihan not in HARGA_LAYANAN:
            print("[!] Pilihan layanan tidak valid.")
            return

        try:
            berat = float(input("Berat (kg)     : ").strip())
            if berat <= 0:
                print("[!] Berat harus lebih dari 0.")
                return
        except ValueError:
            print("[!] Input berat harus berupa angka (contoh: 3 atau 2.5).")
            return

        nama_layanan, harga_per_kg = HARGA_LAYANAN[pilihan]
        total_harga = int(berat * harga_per_kg)
        id_pesanan = self.buat_id()

        data_baru = {
            "id": id_pesanan,
            "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "nama": nama,
            "no_hp": no_hp,
            "layanan": nama_layanan,
            "berat": berat,
            "total": total_harga,
            "status": "Antre",
        }

        self.pesanan.append(data_baru)
        self.simpan_data()

        print("\n--- STRUK PESANAN ---")
        print(f"ID Pesanan : {id_pesanan}")
        print(f"Pelanggan  : {nama}")
        print(f"Layanan    : {nama_layanan} ({berat} kg)")
        print(f"Total      : Rp {total_harga:,}")
        print("Status     : Antre")
        print("---------------------")
        print("[✓] Pesanan berhasil disimpan!")

    def tampilkan_semua(self):
        print("\n=== DAFTAR PESANAN AKTIF ===")
        if not self.pesanan:
            print("Belum ada data pesanan.")
            return

        print(f"{'ID':<9} | {'Tanggal':<16} | {'Nama':<15} | {'Layanan':<16} | {'Berat':<6} | {'Total':<11} | {'Status'}")
        print("-" * 92)
        for p in self.pesanan:
            print(
                f"{p['id']:<9} | {p['tanggal']:<16} | {p['nama'][:15]:<15} | "
                f"{p['layanan']:<16} | {p['berat']:<4}kg | Rp {p['total']:<8,} | {p['status']}"
            )

    def update_status(self):
        print("\n=== UPDATE STATUS PESANAN ===")
        id_cari = input("Masukkan ID Pesanan (contoh LND-001): ").strip().upper()
        p = self.cari_id(id_cari)
        if p is None:
            print(f"[!] Pesanan dengan ID {id_cari} tidak ditemukan.")
            return

        print(f"Pesanan ditemukan: {p['nama']} (Status saat ini: {p['status']})")
        print("Pilih status baru:")
        for i, s in enumerate(DAFTAR_STATUS, 1):
            print(f"  {i}. {s}")
        try:
            idx = int(input("Pilih (1-4): ")) - 1
        except ValueError:
            print("[!] Masukkan angka 1-4.")
            return
        if not 0 <= idx < len(DAFTAR_STATUS):
            print("[!] Pilihan tidak valid.")
            return

        p["status"] = DAFTAR_STATUS[idx]
        if p["status"] == "Diambil":
            self.arsipkan_yang_diambil()
            print(f"[✓] {id_cari} sudah diambil dan dihapus dari daftar aktif.")
        else:
            self.simpan_data()
            print(f"[✓] Status {id_cari} berhasil diubah menjadi '{p['status']}'.")

    def hapus_pesanan(self):
        """Hapus permanen, untuk pesanan yang salah input atau batal."""
        print("\n=== HAPUS PESANAN ===")
        id_cari = input("Masukkan ID Pesanan (contoh LND-001): ").strip().upper()
        p = self.cari_id(id_cari)
        if p is None:
            print(f"[!] Pesanan dengan ID {id_cari} tidak ditemukan.")
            return

        yakin = input(f"Hapus permanen pesanan {p['nama']}? (y/n): ").strip().lower()
        if yakin != "y":
            print("Batal menghapus.")
            return

        self.pesanan.remove(p)
        self.simpan_data()
        print(f"[✓] Pesanan {id_cari} berhasil dihapus.")

    def cari_pesanan(self):
        print("\n=== CARI PESANAN ===")
        keyword = input("Masukkan ID atau Nama Pelanggan: ").strip().lower()
        hasil = [
            p for p in self.pesanan
            if keyword in p["id"].lower() or keyword in p["nama"].lower()
        ]
        if not hasil:
            print("Tidak ada pesanan yang cocok.")
            return

        for p in hasil:
            print(
                f"- [{p['id']}] {p['nama']} | {p['layanan']} ({p['berat']} kg) | "
                f"Rp {p['total']:,} | Status: {p['status']} | Tgl: {p['tanggal']}"
            )

    def laporan_ringkas(self):
        print("\n=== LAPORAN RINGKAS ===")
        semua = self.pesanan + self.riwayat
        selesai = sum(1 for p in semua if p["status"] in ("Selesai", "Diambil"))

        print(f"Total Pesanan    : {len(semua)}")
        print(f"Sedang Proses    : {len(semua) - selesai}")
        print(f"Selesai/Diambil  : {selesai}")
        print(f"Total Omzet      : Rp {sum(p['total'] for p in semua):,}")


def main():
    app = SistemLaundry()

    while True:
        print("\n===============================")
        print("   SISTEM MANAJEMEN LAUNDRY")
        print("===============================")
        print("1. Tambah Pesanan Baru")
        print("2. Lihat Semua Pesanan")
        print("3. Update Status Pesanan")
        print("4. Cari Pesanan")
        print("5. Laporan Ringkas")
        print("6. Hapus Pesanan")
        print("7. Edit Pesanan")
        print("0. Keluar")
        print("===============================")

        menu = input("Pilih menu (0-7): ").strip()

        if menu == "1":
            fitur_pesanan.tambah_pesanan(app, HARGA_LAYANAN)
        elif menu == "2":
            app.tampilkan_semua()
        elif menu == "3":
            app.update_status()
        elif menu == "4":
            app.cari_pesanan()
        elif menu == "5":
            app.laporan_ringkas()
        elif menu == "6":
            app.hapus_pesanan()
        elif menu == "7":
            fitur_pesanan.edit_pesanan(app, HARGA_LAYANAN)
        elif menu == "0":
            print("Terima kasih! Sampai jumpa.")
            break
        else:
            print("[!] Menu tidak tersedia, silakan pilih 0-7.")


if __name__ == "__main__":
    main()
