"""
=============================================================
  SISTEM ATM SEDERHANA - PROYEK AKHIR ALGORITMA & PEMROGRAMAN
  Implementasi: Pemrograman Berbasis Objek (OOP) Python
=============================================================
"""
import streamlit as st
import csv
import os
from datetime import datetime


# ─────────────────────────────────────────────
#  CLASS: Akun — Representasi data akun pengguna
# ─────────────────────────────────────────────
class Akun:
    """Menyimpan atribut satu akun pengguna ATM."""

    def __init__(self, nomor_rekening: str, nama: str, pin: str, saldo: float):
        self.nomor_rekening = nomor_rekening
        self.nama = nama
        self.pin = pin
        self.saldo = saldo

    def to_dict(self) -> dict:
        """Mengonversi objek Akun ke dictionary untuk penulisan CSV."""
        return {
            "nomor_rekening": self.nomor_rekening,
            "nama": self.nama,
            "pin": self.pin,
            "saldo": self.saldo,
        }


# ─────────────────────────────────────────────
#  CLASS: Transaksi — Catatan satu transaksi
# ─────────────────────────────────────────────
class Transaksi:
    """Menyimpan atribut satu record transaksi keuangan."""

    def __init__(self, nomor_rekening: str, jenis: str, nominal: float, keterangan: str = ""):
        self.nomor_rekening = nomor_rekening
        self.jenis = jenis
        self.nominal = nominal
        self.keterangan = keterangan
        self.waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self) -> dict:
        """Mengonversi objek Transaksi ke dictionary untuk penulisan CSV."""
        return {
            "nomor_rekening": self.nomor_rekening,
            "jenis": self.jenis,
            "nominal": self.nominal,
            "keterangan": self.keterangan,
            "waktu": self.waktu,
        }


# ─────────────────────────────────────────────
#  CLASS: ATM — Inti sistem operasional mesin ATM
# ─────────────────────────────────────────────
class ATM:
    """Mengelola seluruh operasional sistem ATM: file I/O, autentikasi, dan menu."""

    FILE_AKUN = "akun.csv"
    FILE_TRANSAKSI = "transaksi.csv"
    HEADER_AKUN = ["nomor_rekening", "nama", "pin", "saldo"]
    HEADER_TRANSAKSI = ["nomor_rekening", "jenis", "nominal", "keterangan", "waktu"]
    MAX_PERCOBAAN_PIN = 3

    def __init__(self):
        self.akun_list: list[Akun] = []
        self.transaksi_list: list[Transaksi] = []
        self.akun_aktif: Akun | None = None
        self._inisialisasi_file()
        self._muat_data()

    # ── Manajemen File CSV ──────────────────────

    def _inisialisasi_file(self):
        """Membuat file CSV dengan data dummy jika belum ada."""
        if not os.path.exists(self.FILE_AKUN):
            data_dummy = [
                {"nomor_rekening": "1001", "nama": "Budi Santoso",   "pin": "1234", "saldo": 5000000},
                {"nomor_rekening": "1002", "nama": "Siti Rahayu",    "pin": "5678", "saldo": 3200000},
                {"nomor_rekening": "1003", "nama": "Agus Prasetyo",  "pin": "9999", "saldo": 1750000},
            ]
            with open(self.FILE_AKUN, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self.HEADER_AKUN)
                writer.writeheader()
                writer.writerows(data_dummy)

        if not os.path.exists(self.FILE_TRANSAKSI):
            with open(self.FILE_TRANSAKSI, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self.HEADER_TRANSAKSI)
                writer.writeheader()

    def _muat_data(self):
        """Membaca data dari file CSV dan memuatnya ke memori."""
        self.akun_list.clear()
        self.transaksi_list.clear()

        with open(self.FILE_AKUN, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                self.akun_list.append(
                    Akun(row["nomor_rekening"], row["nama"], row["pin"], float(row["saldo"]))
                )

        with open(self.FILE_TRANSAKSI, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                t = Transaksi(row["nomor_rekening"], row["jenis"], float(row["nominal"]), row["keterangan"])
                t.waktu = row["waktu"]
                self.transaksi_list.append(t)

    def _simpan_akun(self):
        """Menulis ulang seluruh data akun dari memori ke file CSV."""
        with open(self.FILE_AKUN, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.HEADER_AKUN)
            writer.writeheader()
            writer.writerows([a.to_dict() for a in self.akun_list])

    def _tambah_transaksi(self, transaksi: Transaksi):
        """Menambahkan satu record transaksi ke memori dan mengapendnya ke CSV."""
        self.transaksi_list.append(transaksi)
        with open(self.FILE_TRANSAKSI, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.HEADER_TRANSAKSI)
            writer.writerow(transaksi.to_dict())

    # ── Pencarian & Validasi ────────────────────

    def _cari_akun(self, nomor_rekening: str) -> Akun | None:
        """Mencari dan mengembalikan objek Akun berdasarkan nomor rekening."""
        for akun in self.akun_list:
            if akun.nomor_rekening == nomor_rekening:
                return akun
        return None

    def _validasi_nominal(self, teks: str) -> float | None:
        """Memvalidasi dan mengonversi input nominal menjadi float positif."""
        try:
            nilai = float(teks.replace(",", "").replace(".", ""))
            if nilai <= 0:
                return None
            return nilai
        except ValueError:
            return None

    # ── Tampilan Antarmuka ──────────────────────

    def _cetak_baris(self, karakter: str = "─", panjang: int = 50):
        """Mencetak garis pemisah visual di terminal."""
        print(karakter * panjang)

    def _header_atm(self):
        """Menampilkan header utama program ATM."""
        self._cetak_baris("═")
        print("         ██████╗  ██████╗████████╗███╗   ███╗")
        print("        ██╔═══██╗██╔════╝╚══██╔══╝████╗ ████║")
        print("        ██║   ██║██║        ██║   ██╔████╔██║")
        print("        ██║   ██║██║        ██║   ██║╚██╔╝██║")
        print("        ╚██████╔╝╚██████╗   ██║   ██║ ╚═╝ ██║")
        print("         ╚═════╝  ╚═════╝   ╚═╝   ╚═╝     ╚═╝")
        print("        Sistem ATM Sederhana  |  Python OOP")
        self._cetak_baris("═")

    def _format_rupiah(self, nominal: float) -> str:
        """Memformat angka menjadi string format Rupiah Indonesia."""
        return f"Rp {nominal:,.0f}".replace(",", ".")

    # ── Autentikasi Login ───────────────────────

    def _login(self) -> bool:
        """Menangani proses autentikasi nomor rekening dan PIN pengguna."""
        print("\n  Selamat Datang di ATM")
        self._cetak_baris()

        nomor = input("  Nomor Rekening : ").strip()
        akun = self._cari_akun(nomor)

        if akun is None:
            print("  [!] Nomor rekening tidak ditemukan.")
            return False

        for percobaan in range(1, self.MAX_PERCOBAAN_PIN + 1):
            pin = input(f"  Masukkan PIN ({percobaan}/{self.MAX_PERCOBAAN_PIN}) : ").strip()
            if pin == akun.pin:
                self.akun_aktif = akun
                print(f"\n  Halo, {akun.nama}! Login berhasil.")
                return True
            else:
                sisa = self.MAX_PERCOBAAN_PIN - percobaan
                if sisa > 0:
                    print(f"  [!] PIN salah. Sisa percobaan: {sisa}")

        print("  [!] Akun diblokir sementara karena 3x salah PIN.")
        return False

    # ── Fitur-Fitur ATM ─────────────────────────

    def _cek_saldo(self):
        """Menampilkan saldo terkini akun yang sedang aktif."""
        self._cetak_baris()
        print("  CEK SALDO")
        self._cetak_baris()
        print(f"  Rekening  : {self.akun_aktif.nomor_rekening}")
        print(f"  Nama      : {self.akun_aktif.nama}")
        print(f"  Saldo     : {self._format_rupiah(self.akun_aktif.saldo)}")
        self._cetak_baris()
        input("  Tekan Enter untuk kembali...")

    def _tarik_tunai(self):
        """Melakukan penarikan saldo dengan validasi kecukupan saldo."""
        self._cetak_baris()
        print("  TARIK TUNAI")
        self._cetak_baris()
        print(f"  Saldo saat ini: {self._format_rupiah(self.akun_aktif.saldo)}")

        nominal = self._validasi_nominal(input("  Nominal Tarik : Rp ").strip())
        if nominal is None:
            print("  [!] Nominal tidak valid. Masukkan angka positif.")
            input("  Tekan Enter untuk kembali...")
            return

        if nominal > self.akun_aktif.saldo:
            print("  [!] Saldo tidak mencukupi.")
            input("  Tekan Enter untuk kembali...")
            return

        self.akun_aktif.saldo -= nominal
        self._simpan_akun()
        self._tambah_transaksi(Transaksi(self.akun_aktif.nomor_rekening, "Tarik Tunai", nominal))

        print(f"\n  Penarikan {self._format_rupiah(nominal)} berhasil.")
        print(f"  Saldo tersisa: {self._format_rupiah(self.akun_aktif.saldo)}")
        self._cetak_baris()
        input("  Tekan Enter untuk kembali...")

    def _setor_tunai(self):
        """Menambahkan saldo akun sesuai nominal setor yang dimasukkan."""
        self._cetak_baris()
        print("  SETOR TUNAI")
        self._cetak_baris()

        nominal = self._validasi_nominal(input("  Nominal Setor : Rp ").strip())
        if nominal is None:
            print("  [!] Nominal tidak valid. Masukkan angka positif.")
            input("  Tekan Enter untuk kembali...")
            return

        self.akun_aktif.saldo += nominal
        self._simpan_akun()
        self._tambah_transaksi(Transaksi(self.akun_aktif.nomor_rekening, "Setor Tunai", nominal))

        print(f"\n  Setor {self._format_rupiah(nominal)} berhasil.")
        print(f"  Saldo sekarang: {self._format_rupiah(self.akun_aktif.saldo)}")
        self._cetak_baris()
        input("  Tekan Enter untuk kembali...")

    def _transfer(self):
        """Mengirim saldo ke rekening lain dengan validasi rekening tujuan dan saldo."""
        self._cetak_baris()
        print("  TRANSFER ANTAR REKENING")
        self._cetak_baris()
        print(f"  Saldo saat ini: {self._format_rupiah(self.akun_aktif.saldo)}")

        nomor_tujuan = input("  Rekening Tujuan : ").strip()
        if nomor_tujuan == self.akun_aktif.nomor_rekening:
            print("  [!] Tidak dapat transfer ke rekening sendiri.")
            input("  Tekan Enter untuk kembali...")
            return

        akun_tujuan = self._cari_akun(nomor_tujuan)
        if akun_tujuan is None:
            print("  [!] Rekening tujuan tidak ditemukan.")
            input("  Tekan Enter untuk kembali...")
            return

        print(f"  Nama Penerima : {akun_tujuan.nama}")
        nominal = self._validasi_nominal(input("  Nominal Transfer : Rp ").strip())
        if nominal is None:
            print("  [!] Nominal tidak valid. Masukkan angka positif.")
            input("  Tekan Enter untuk kembali...")
            return

        if nominal > self.akun_aktif.saldo:
            print("  [!] Saldo tidak mencukupi.")
            input("  Tekan Enter untuk kembali...")
            return

        konfirmasi = input(
            f"\n  Transfer {self._format_rupiah(nominal)} ke {akun_tujuan.nama}? (y/n): "
        ).strip().lower()

        if konfirmasi != "y":
            print("  Transfer dibatalkan.")
            input("  Tekan Enter untuk kembali...")
            return

        self.akun_aktif.saldo -= nominal
        akun_tujuan.saldo += nominal
        self._simpan_akun()

        keterangan_keluar = f"Transfer ke {akun_tujuan.nomor_rekening} - {akun_tujuan.nama}"
        keterangan_masuk  = f"Transfer dari {self.akun_aktif.nomor_rekening} - {self.akun_aktif.nama}"
        self._tambah_transaksi(Transaksi(self.akun_aktif.nomor_rekening, "Transfer Keluar", nominal, keterangan_keluar))
        self._tambah_transaksi(Transaksi(akun_tujuan.nomor_rekening, "Transfer Masuk", nominal, keterangan_masuk))

        print(f"\n  Transfer berhasil!")
        print(f"  Saldo tersisa: {self._format_rupiah(self.akun_aktif.saldo)}")
        self._cetak_baris()
        input("  Tekan Enter untuk kembali...")

    def _riwayat_transaksi(self):
        """Menampilkan seluruh riwayat transaksi milik akun yang aktif."""
        self._cetak_baris()
        print("  RIWAYAT TRANSAKSI")
        self._cetak_baris()

        riwayat = [t for t in self.transaksi_list if t.nomor_rekening == self.akun_aktif.nomor_rekening]

        if not riwayat:
            print("  Belum ada riwayat transaksi.")
        else:
            for idx, t in enumerate(reversed(riwayat), start=1):
                tanda = "+" if "Masuk" in t.jenis or "Setor" in t.jenis else "-"
                print(f"\n  [{idx}] {t.waktu}")
                print(f"      Jenis     : {t.jenis}")
                print(f"      Nominal   : {tanda} {self._format_rupiah(t.nominal)}")
                if t.keterangan:
                    print(f"      Ket.      : {t.keterangan}")
                self._cetak_baris("·")

        input("\n  Tekan Enter untuk kembali...")

    # ── Menu Utama & Loop Program ───────────────

    def _tampilkan_menu(self):
        """Menampilkan pilihan menu utama ATM di terminal."""
        print(f"\n  Halo, {self.akun_aktif.nama}")
        self._cetak_baris()
        print("  MENU UTAMA")
        self._cetak_baris()
        print("  [1] Cek Saldo")
        print("  [2] Tarik Tunai")
        print("  [3] Setor Tunai")
        print("  [4] Transfer")
        print("  [5] Riwayat Transaksi")
        print("  [0] Keluar / Logout")
        self._cetak_baris()

    def _menu_loop(self):
        """Menjalankan loop interaktif menu ATM sampai pengguna logout."""
        MENU = {
            "1": self._cek_saldo,
            "2": self._tarik_tunai,
            "3": self._setor_tunai,
            "4": self._transfer,
            "5": self._riwayat_transaksi,
        }

        while True:
            os.system("cls" if os.name == "nt" else "clear")
            self._tampilkan_menu()
            pilihan = input("  Pilihan Anda : ").strip()

            if pilihan == "0":
                print(f"\n  Terima kasih, {self.akun_aktif.nama}. Sampai jumpa!\n")
                self.akun_aktif = None
                break
            elif pilihan in MENU:
                os.system("cls" if os.name == "nt" else "clear")
                MENU[pilihan]()
            else:
                print("  [!] Pilihan tidak valid.")
                input("  Tekan Enter untuk kembali...")

    def jalankan(self):
        """Entry point utama: menampilkan header dan menjalankan siklus login-menu."""
        while True:
            os.system("cls" if os.name == "nt" else "clear")
            self._header_atm()

            if self._login():
                self._menu_loop()
            else:
                input("\n  Tekan Enter untuk mencoba lagi...")

            lanjut = input("\n  Gunakan ATM lagi? (y/n): ").strip().lower()
            if lanjut != "y":
                os.system("cls" if os.name == "nt" else "clear")
                self._cetak_baris("═")
                print("  Sistem ATM dimatikan. Terima kasih!")
                self._cetak_baris("═")
                break


# ─────────────────────────────────────────────
#  ENTRY POINT PROGRAM
# ─────────────────────────────────────────────
if __name__ == "__main__":
    atm = ATM()
    atm.jalankan()
salinin kodenya