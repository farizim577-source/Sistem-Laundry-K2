"""Fitur pesanan dan validasi input (bagian Farizi)."""
import math
import re
from datetime import datetime

MAKS_BERAT = 100  # kg, sesuaikan dengan kapasitas laundry


def validasi_nama(teks):
    nama = " ".join(teks.split())
    boleh = all(c.isalpha() or c in " .'-" for c in nama)
    return nama if boleh and sum(c.isalpha() for c in nama) >= 2 else None


def validasi_hp(teks):
    hp = teks.replace(" ", "").replace("-", "")
    return hp if re.fullmatch(r"(\+62|62|0)8[0-9]{7,11}", hp) else None


def validasi_berat(teks):
    try:
        berat = float(teks.strip().replace(",", "."))
    except ValueError:
        return None
    return berat if math.isfinite(berat) and 0 < berat <= MAKS_BERAT else None


def minta(label, validasi, pesan_salah, lama=None):
    """Ulangi input sampai valid. Saat edit, Enter memakai nilai lama."""
    while True:
        teks = input(label).strip()
        if not teks and lama is not None:
            return lama
        hasil = validasi(teks)
        if hasil is not None:
            return hasil
        print(pesan_salah)


def pilih_layanan(daftar_harga, lama=None):
    for kode, (nama, harga) in daftar_harga.items():
        print(f"{kode}. {nama} (Rp {harga:,}/kg)")
    return minta("Pilih layanan: ", lambda t: daftar_harga.get(
        int(t) if t.isdigit() and int(t) in daftar_harga else t),
        "Pilihan layanan tidak ada.", lama)


def tambah_pesanan(data, daftar_harga):
    nama = minta("Nama pelanggan: ", validasi_nama,
                 "Nama minimal 2 huruf, tanpa angka.")
    hp = minta("No. WhatsApp: ", validasi_hp,
               "Nomor tidak valid. Contoh: 081234567890")
    layanan, harga = pilih_layanan(daftar_harga)
    berat = minta("Berat (kg): ", validasi_berat,
                  f"Berat harus angka, lebih dari 0, maksimal {MAKS_BERAT} kg.")
    pesanan = {
        "id": data.buat_id(),
        "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "nama": nama, "no_hp": hp, "layanan": layanan,
        "berat": berat, "total": int(berat * harga), "status": "Antre",
    }
    data.pesanan.append(pesanan)
    data.simpan_data()
    print(f"Tersimpan. ID {pesanan['id']}, total Rp {pesanan['total']:,}")
    return pesanan


def edit_pesanan(data, daftar_harga):
    p = data.cari_id(input("ID pesanan: ").strip().upper())
    if p is None or p["status"] != "Antre":
        print("Pesanan tidak ditemukan atau sudah diproses.")
        return
    print("Tekan Enter jika tidak ingin mengubah.")
    nama = minta(f"Nama [{p['nama']}]: ", validasi_nama,
                 "Nama tidak valid.", p["nama"])
    hp = minta(f"WhatsApp [{p['no_hp']}]: ", validasi_hp,
               "Nomor tidak valid.", p["no_hp"])
    lama = next((v for v in daftar_harga.values() if v[0] == p["layanan"]), None)
    layanan, harga = pilih_layanan(daftar_harga, lama)
    berat = minta(f"Berat [{p['berat']}]: ", validasi_berat,
                  "Berat tidak valid.", p["berat"])
    p.update(nama=nama, no_hp=hp, layanan=layanan, berat=berat,
             total=int(berat * harga))
    data.simpan_data()
    print(f"Pesanan diperbarui, total Rp {p['total']:,}")
