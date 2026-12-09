
"""
Pengujian CRUD ParkirService.

Pengujian menggunakan database sementara,
sehingga database utama parkir.db tidak berubah.

Jalankan dari folder src:
python -m unittest test_service_crud -v
"""

import tempfile
import unittest
from pathlib import Path

import database.connection as db_connection

from database.connection import initialize_database
from gedung_parkir import GedungParkir, Motor
from services.parkir_service import ParkirService
from exception import (
    ParkirError,
    TiketTidakDitemukanError
)


class TestParkirServiceCRUD(unittest.TestCase):

    def setUp(self):
        """
        Menyiapkan database sementara untuk setiap pengujian.
        """

        self.temp_dir = tempfile.TemporaryDirectory()

        db_connection.DATABASE_PATH = (
            Path(self.temp_dir.name) / "test_parkir.db"
        )

        initialize_database()

        self.gedung = GedungParkir("Gedung Uji")
        self.service = ParkirService(self.gedung)

    def tearDown(self):
        """
        Membersihkan database sementara.
        """

        self.temp_dir.cleanup()

    # ==========================================
    # CREATE, READ, UPDATE
    # ==========================================

    def test_create_read_update_parkir(self):

        kendaraan = Motor("DK1234TEST")

        # CREATE: Memasukkan kendaraan untuk parkir.
        tiket = self.service.parkir(kendaraan, 8)

        self.assertIsNotNone(tiket)

        # READ: Memastikan tiket tersimpan.
        semua_tiket = self.service.ambil_semua_tiket()

        self.assertEqual(len(semua_tiket), 1)

        # UPDATE: Memproses kendaraan keluar.
        biaya = self.service.keluar(
            tiket.id_tiket,
            9
        )

        self.assertGreaterEqual(biaya, 0)

        # Memastikan waktu keluar sudah diperbarui.
        data_tiket = self.service.ambil_semua_tiket()[0]

        self.assertEqual(data_tiket["waktu_keluar"], 9)

        # Memastikan slot kembali kosong.
        semua_slot = self.service.ambil_semua_slot()

        slot = next(
            s for s in semua_slot
            if s["nomor_slot"] == tiket.slot.nomor_slot
        )

        self.assertEqual(slot["status"], "KOSONG")

    # ==========================================
    # DELETE TIKET AKTIF
    # ==========================================

    def test_delete_tiket_aktif_ditolak(self):

        tiket = self.service.parkir(
            Motor("DK5678TEST"),
            10
        )

        with self.assertRaises(ParkirError):
            self.service.hapus_tiket(tiket.id_tiket)

        # Tiket tetap tersimpan.
        self.assertEqual(
            len(self.service.ambil_semua_tiket()),
            1
        )

    # ==========================================
    # DELETE TIKET, KENDARAAN, DAN SLOT
    # ==========================================

    def test_delete_tiket_kendaraan_dan_slot(self):

        tiket = self.service.parkir(
            Motor("DK9999TEST"),
            12
        )

        self.service.keluar(
            tiket.id_tiket,
            13
        )

        plat = tiket.kendaraan.plat_nomor
        nomor_slot = tiket.slot.nomor_slot

        # Kendaraan tidak boleh dihapus karena masih
        # memiliki riwayat tiket.
        with self.assertRaises(ParkirError):
            self.service.hapus_kendaraan(plat)

        # Slot tidak boleh dihapus karena masih
        # memiliki riwayat tiket.
        with self.assertRaises(ParkirError):
            self.service.hapus_slot(nomor_slot)

        # Hapus tiket terlebih dahulu.
        self.assertTrue(
            self.service.hapus_tiket(tiket.id_tiket)
        )

        # Setelah tiket dihapus, kendaraan dan slot
        # boleh dihapus.
        self.assertTrue(
            self.service.hapus_kendaraan(plat)
        )

        self.assertTrue(
            self.service.hapus_slot(nomor_slot)
        )

        # Pastikan data benar-benar sudah tidak ada.
        self.assertIsNone(
            self.service.kendaraan_repo.cari_kendaraan(plat)
        )

        self.assertIsNone(
            self.service.slot_repo.cari_slot(nomor_slot)
        )

    # ==========================================
    # DELETE DATA YANG TIDAK DITEMUKAN
    # ==========================================

    def test_delete_data_tidak_ditemukan(self):

        self.assertFalse(
            self.service.hapus_kendaraan("TIDAKADA")
        )

        self.assertFalse(
            self.service.hapus_slot("Z999")
        )

        with self.assertRaises(TiketTidakDitemukanError):
            self.service.hapus_tiket(999999)


if __name__ == "__main__":
    unittest.main()
