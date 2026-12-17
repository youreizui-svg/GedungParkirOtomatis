from database.connection import get_connection

from gedung_parkir import (
    GedungParkir,
    TiketParkir,
    Motor,
    Mobil,
    MobilListrik
)

from exception import (
    ParkirError,
    KendaraanTidakDidukungError,
    TiketTidakDitemukanError
)

from repositories.kendaraan_repository import KendaraanRepository
from repositories.slot_repository import SlotRepository
from repositories.tiket_repository import TiketRepository


class ParkirService:
    """
    Service layer untuk menghubungkan model OOP,
    repository, dan database SQLite.
    """

    def __init__(self, gedung):
        self.gedung = gedung

        self.kendaraan_repo = KendaraanRepository()
        self.slot_repo = SlotRepository()
        self.tiket_repo = TiketRepository()

        # Menyimpan informasi tiket aktif yang datanya tidak konsisten.
        self.tiket_bermasalah = []

        self.sinkronisasi_slot()
        self.muat_parkir_aktif()

    # ==================================================
    # 1. SINKRONISASI SLOT
    # ==================================================

    def sinkronisasi_slot(self):
        """
        Memastikan seluruh slot dalam model gedung
        tersedia di database.
        """

        for lantai in self.gedung.daftar_lantai:
            for slot in lantai.daftar_slot:

                data_slot = self.slot_repo.cari_slot(
                    slot.nomor_slot
                )

                if data_slot is None:
                    self.slot_repo.tambah_slot(
                        slot.nomor_slot,
                        slot.jenis_slot
                    )

    # ==================================================
    # 2. MENCARI SLOT
    # ==================================================

    def cari_slot(self, nomor_slot):
        for lantai in self.gedung.daftar_lantai:
            for slot in lantai.daftar_slot:

                if slot.nomor_slot == nomor_slot:
                    return slot

        return None

    # ==================================================
    # 3. MEMBUAT OBJEK KENDARAAN
    # ==================================================

    def buat_objek_kendaraan(self, data):
        jenis = data["jenis_kendaraan"]
        plat = data["plat_nomor"]

        if jenis == "Motor":
            return Motor(plat)

        elif jenis == "Mobil":
            return Mobil(plat)

        elif jenis == "MobilListrik":
            return MobilListrik(plat)

        raise KendaraanTidakDidukungError(
            f"Jenis kendaraan tidak dikenal: {jenis}",
            jenis_kendaraan=jenis
        )

    # ==================================================
    # 4. MEMUAT PARKIR AKTIF
    # ==================================================

    def muat_parkir_aktif(self):
        """
        Memulihkan data kendaraan yang masih parkir
        ketika aplikasi dijalankan kembali.
        """

        semua_tiket = self.tiket_repo.ambil_semua_tiket()

        nomor_terbesar = 0

        for data in semua_tiket:
            nomor_terbesar = max(
                nomor_terbesar,
                int(data["id_tiket"])
            )

        GedungParkir.nomor_tiket = nomor_terbesar + 1

        connection = get_connection()

        try:
            # Atur ulang seluruh slot dalam satu transaksi.
            for lantai in self.gedung.daftar_lantai:
                for slot in lantai.daftar_slot:

                    self.slot_repo.ubah_status_slot(
                        slot.nomor_slot,
                        "KOSONG",
                        connection
                    )

            # Pulihkan kendaraan yang tiketnya masih aktif.
            for data in semua_tiket:

                if data["waktu_keluar"] is not None:
                    continue

                kendaraan = self.buat_objek_kendaraan(data)

                slot = self.cari_slot(data["nomor_slot"])

                if slot is None:
                    raise ParkirError(
                        "Slot pada tiket tidak ditemukan.",
                        nomor_slot=data["nomor_slot"]
                    )

                if not slot.tersedia():
                    raise ParkirError(
                        "Terjadi konflik penggunaan slot.",
                        nomor_slot=slot.nomor_slot
                    )

                # Periksa kecocokan jenis kendaraan dengan slot.
                if not slot.cocok(kendaraan):
                    info_masalah = {
                        "id_tiket": data["id_tiket"],
                        "plat_nomor": kendaraan.plat_nomor,
                        "nomor_slot": slot.nomor_slot,
                        "jenis_kendaraan": data["jenis_kendaraan"],
                        "jenis_slot": slot.jenis_slot
                    }

                    self.tiket_bermasalah.append(info_masalah)

                    # Slot tetap dianggap terisi di database.
                    berhasil = self.slot_repo.ubah_status_slot(
                        slot.nomor_slot,
                        "TERISI",
                        connection
                    )

                    if not berhasil:
                        raise ParkirError(
                            "Gagal mengamankan status slot bermasalah.",
                            nomor_slot=slot.nomor_slot
                        )

                    continue

                slot.tempati(kendaraan)

                tiket = TiketParkir(
                    str(data["id_tiket"]),
                    kendaraan,
                    slot,
                    data["waktu_masuk"]
                )

                self.gedung.daftar_tiket.append(tiket)

                berhasil = self.slot_repo.ubah_status_slot(
                    slot.nomor_slot,
                    "TERISI",
                    connection
                )

                if not berhasil:
                    raise ParkirError(
                        "Gagal memulihkan status slot.",
                        nomor_slot=slot.nomor_slot
                    )

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    # ==================================================
    # 5. PARKIR KENDARAAN
    # ==================================================

    def parkir(self, kendaraan, waktu_masuk):
        """
        Memproses parkir dan menyimpan kendaraan,
        tiket, serta status slot dalam satu transaksi.
        """

        # Cegah parkir baru jika masih ada data bermasalah.
        if self.tiket_bermasalah:
            daftar_masalah = ", ".join(
                f'{item["plat_nomor"]} pada slot {item["nomor_slot"]}'
                for item in self.tiket_bermasalah
            )

            raise ParkirError(
                "Parkir baru sementara dinonaktifkan karena ada data "
                f"tiket aktif yang perlu diperbaiki: {daftar_masalah}. "
                "Perbaiki data tersebut di database, lalu jalankan ulang aplikasi."
            )

        # Proses validasi dan parkir pada model OOP.
        tiket = self.gedung.parkir(
            kendaraan,
            waktu_masuk
        )

        connection = None

        try:
            connection = get_connection()

            # ------------------------------------------
            # CREATE / READ KENDARAAN
            # ------------------------------------------

            data_kendaraan = self.kendaraan_repo.cari_kendaraan(
                kendaraan.plat_nomor,
                connection
            )

            if data_kendaraan is None:

                id_kendaraan = self.kendaraan_repo.tambah_kendaraan(
                    kendaraan.plat_nomor,
                    type(kendaraan).__name__,
                    kendaraan.tarif_per_jam,
                    connection
                )

            else:
                id_kendaraan = data_kendaraan["id_kendaraan"]

            # ------------------------------------------
            # READ SLOT
            # ------------------------------------------

            data_slot = self.slot_repo.cari_slot(
                tiket.slot.nomor_slot,
                connection
            )

            if data_slot is None:
                raise ParkirError(
                    "Slot tidak ditemukan dalam database.",
                    nomor_slot=tiket.slot.nomor_slot
                )

            # ------------------------------------------
            # CREATE TIKET
            # ------------------------------------------

            self.tiket_repo.tambah_tiket(
                int(tiket.id_tiket),
                id_kendaraan,
                data_slot["id_slot"],
                waktu_masuk,
                connection
            )

            # ------------------------------------------
            # UPDATE STATUS SLOT
            # ------------------------------------------

            berhasil = self.slot_repo.ubah_status_slot(
                tiket.slot.nomor_slot,
                "TERISI",
                connection
            )

            if not berhasil:
                raise ParkirError(
                    "Gagal memperbarui status slot.",
                    nomor_slot=tiket.slot.nomor_slot
                )

            # Semua operasi berhasil.
            connection.commit()

            return tiket

        except Exception:
            # Batalkan seluruh perubahan database.
            if connection is not None:
                connection.rollback()

            # Pulihkan kondisi model OOP.
            tiket.slot.kosongkan()

            if tiket in self.gedung.daftar_tiket:
                self.gedung.daftar_tiket.remove(tiket)

            raise

        finally:
            if connection is not None:
                connection.close()

    # ==================================================
    # 6. KENDARAAN KELUAR
    # ==================================================

    def keluar(self, id_tiket, waktu_keluar):
        """
        Memproses kendaraan keluar dan memperbarui
        tiket serta slot dalam satu transaksi.
        """

        # ----------------------------------------------
        # MENCARI TIKET AKTIF
        # ----------------------------------------------

        tiket = None

        for data in self.gedung.daftar_tiket:

            if (
                str(data.id_tiket) == str(id_tiket)
                and data.waktu_keluar is None
            ):
                tiket = data
                break

        if tiket is None:
            raise TiketTidakDitemukanError(
                "Tiket tidak ditemukan atau sudah keluar.",
                id_tiket=id_tiket
            )

        slot = tiket.slot
        kendaraan = tiket.kendaraan

        # Proses keluar melalui model OOP.
        # Model akan memvalidasi waktu dan menghitung biaya.
        biaya = self.gedung.keluar(
            id_tiket,
            waktu_keluar
        )

        connection = None

        try:
            connection = get_connection()

            # ------------------------------------------
            # UPDATE TIKET
            # ------------------------------------------

            berhasil_tiket = self.tiket_repo.selesaikan_tiket(
                int(id_tiket),
                waktu_keluar,
                biaya,
                connection
            )

            if not berhasil_tiket:
                raise ParkirError(
                    "Gagal memperbarui data tiket.",
                    id_tiket=id_tiket
                )

            # ------------------------------------------
            # UPDATE STATUS SLOT
            # ------------------------------------------

            berhasil_slot = self.slot_repo.ubah_status_slot(
                slot.nomor_slot,
                "KOSONG",
                connection
            )

            if not berhasil_slot:
                raise ParkirError(
                    "Gagal memperbarui status slot.",
                    nomor_slot=slot.nomor_slot
                )

            # Kedua operasi berhasil.
            connection.commit()

            return biaya

        except Exception:
            # Batalkan seluruh perubahan database.
            if connection is not None:
                connection.rollback()

            # Pulihkan kondisi model OOP.
            tiket.waktu_keluar = None

            if slot.tersedia():
                slot.tempati(kendaraan)

            raise

        finally:
            if connection is not None:
                connection.close()

    # ==================================================
    # 7. READ SEMUA TIKET
    # ==================================================

    def ambil_semua_tiket(self):
        return self.tiket_repo.ambil_semua_tiket()

    # ==================================================
    # 8. READ SEMUA KENDARAAN
    # ==================================================

    def ambil_semua_kendaraan(self):
        return self.kendaraan_repo.ambil_semua_kendaraan()

    # ==================================================
    # 9. READ SEMUA SLOT
    # ==================================================

    def ambil_semua_slot(self):
        return self.slot_repo.ambil_semua_slot()

    # ==================================================
    # 10. DELETE TIKET
    # ==================================================

    def hapus_tiket(self, id_tiket):
        """
        Menghapus tiket parkir yang sudah selesai.
        Tiket aktif tidak boleh dihapus.
        """

        connection = get_connection()

        try:
            data_tiket = self.tiket_repo.cari_tiket(
                int(id_tiket),
                connection
            )

            if data_tiket is None:
                raise TiketTidakDitemukanError(
                    "Tiket parkir tidak ditemukan.",
                    id_tiket=id_tiket
                )

            if data_tiket["waktu_keluar"] is None:
                raise ParkirError(
                    "Tiket yang masih aktif tidak boleh dihapus.",
                    id_tiket=id_tiket
                )

            berhasil = self.tiket_repo.hapus_tiket(
                int(id_tiket),
                connection
            )

            if not berhasil:
                raise ParkirError(
                    "Gagal menghapus tiket.",
                    id_tiket=id_tiket
                )

            connection.commit()

            # Hapus tiket dari daftar model jika masih ada.
            self.gedung.daftar_tiket = [
                tiket
                for tiket in self.gedung.daftar_tiket
                if str(tiket.id_tiket) != str(id_tiket)
            ]

            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    # ==================================================
    # 11. DELETE KENDARAAN
    # ==================================================

    def hapus_kendaraan(self, plat_nomor):
        """
        Menghapus kendaraan yang tidak memiliki
        riwayat tiket parkir.
        """

        connection = get_connection()

        try:
            data_kendaraan = self.kendaraan_repo.cari_kendaraan(
                plat_nomor,
                connection
            )

            if data_kendaraan is None:
                return False

            cursor = connection.cursor()

            cursor.execute("""
                SELECT COUNT(*) AS jumlah
                FROM tiket_parkir
                WHERE id_kendaraan = ?
            """, (data_kendaraan["id_kendaraan"],))

            jumlah_tiket = cursor.fetchone()["jumlah"]

            if jumlah_tiket > 0:
                raise ParkirError(
                    "Kendaraan masih memiliki riwayat tiket.",
                    plat_nomor=plat_nomor
                )

            berhasil = self.kendaraan_repo.hapus_kendaraan(
                plat_nomor,
                connection
            )

            if not berhasil:
                raise ParkirError(
                    "Gagal menghapus kendaraan.",
                    plat_nomor=plat_nomor
                )

            connection.commit()

            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    # ==================================================
    # 12. DELETE SLOT
    # ==================================================

    def hapus_slot(self, nomor_slot):
        """
        Menghapus slot yang kosong dan tidak memiliki
        riwayat tiket parkir.
        """

        connection = get_connection()

        try:
            data_slot = self.slot_repo.cari_slot(
                nomor_slot,
                connection
            )

            if data_slot is None:
                return False

            if data_slot["status"] != "KOSONG":
                raise ParkirError(
                    "Slot yang sedang terisi tidak boleh dihapus.",
                    nomor_slot=nomor_slot
                )

            cursor = connection.cursor()

            cursor.execute("""
                SELECT COUNT(*) AS jumlah
                FROM tiket_parkir
                WHERE id_slot = ?
            """, (data_slot["id_slot"],))

            jumlah_tiket = cursor.fetchone()["jumlah"]

            if jumlah_tiket > 0:
                raise ParkirError(
                    "Slot masih memiliki riwayat tiket.",
                    nomor_slot=nomor_slot
                )

            berhasil = self.slot_repo.hapus_slot(
                nomor_slot,
                connection
            )

            if not berhasil:
                raise ParkirError(
                    "Gagal menghapus slot.",
                    nomor_slot=nomor_slot
                )

            connection.commit()

            # Sinkronkan daftar slot pada model gedung.
            for lantai in self.gedung.daftar_lantai:
                lantai.daftar_slot = [
                    slot
                    for slot in lantai.daftar_slot
                    if slot.nomor_slot != nomor_slot
                ]

            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()