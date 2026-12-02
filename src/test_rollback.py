
from database.connection import get_connection

from repositories.kendaraan_repository import KendaraanRepository
from repositories.slot_repository import SlotRepository
from repositories.tiket_repository import TiketRepository


kendaraan_repo = KendaraanRepository()
slot_repo = SlotRepository()
tiket_repo = TiketRepository()

connection = get_connection()

plat_test = "ROLLBACK_TEST"
id_tiket_test = -999999
nomor_slot_test = "M11"

print("\n========== PENGUJIAN ROLLBACK ==========")

try:
    # Pastikan data pengujian belum ada.
    data_lama = kendaraan_repo.cari_kendaraan(
        plat_test,
        connection
    )

    if data_lama is not None:
        raise RuntimeError(
            "Data pengujian sudah ada. Hentikan pengujian."
        )

    tiket_lama = tiket_repo.cari_tiket(
        id_tiket_test,
        connection
    )

    if tiket_lama is not None:
        raise RuntimeError(
            "ID tiket pengujian sudah digunakan."
        )

    # Simpan status slot sebelum pengujian.
    data_slot = slot_repo.cari_slot(
        nomor_slot_test,
        connection
    )

    if data_slot is None:
        raise RuntimeError("Slot pengujian tidak ditemukan.")

    status_awal = data_slot["status"]

    # --------------------------------
    # MULAI TRANSAKSI
    # --------------------------------

    print("\n1. Menambahkan kendaraan pengujian...")

    id_kendaraan = kendaraan_repo.tambah_kendaraan(
        plat_test,
        "Motor",
        2000,
        connection
    )

    print("   CREATE kendaraan berhasil.")

    print("\n2. Menambahkan tiket pengujian...")

    tiket_repo.tambah_tiket(
        id_tiket_test,
        id_kendaraan,
        data_slot["id_slot"],
        8,
        connection
    )

    print("   CREATE tiket berhasil.")

    print("\n3. Mengubah status slot...")

    slot_repo.ubah_status_slot(
        nomor_slot_test,
        "TERISI",
        connection
    )

    print("   UPDATE slot berhasil.")

    # --------------------------------
    # SIMULASI KEGAGALAN
    # --------------------------------

    print("\n4. Mensimulasikan kegagalan transaksi...")

    raise RuntimeError("Simulasi kegagalan transaksi!")

except RuntimeError as error:
    print("\n   Terjadi kegagalan:", error)

    print("\n5. Menjalankan ROLLBACK...")

    connection.rollback()

    print("   ROLLBACK berhasil dijalankan.")

finally:
    connection.close()


# --------------------------------
# MEMERIKSA HASIL ROLLBACK
# --------------------------------

print("\n========== VERIFIKASI ==========")

connection = get_connection()

try:
    kendaraan = kendaraan_repo.cari_kendaraan(plat_test)
    tiket = tiket_repo.cari_tiket(id_tiket_test)
    slot = slot_repo.cari_slot(nomor_slot_test)

    kendaraan_terhapus = kendaraan is None
    tiket_terhapus = tiket is None
    slot_kembali = slot["status"] == status_awal

    print(
        "Kendaraan pengujian dibatalkan:",
        kendaraan_terhapus
    )

    print(
        "Tiket pengujian dibatalkan:",
        tiket_terhapus
    )

    print(
        "Status slot kembali seperti semula:",
        slot_kembali
    )

    if kendaraan_terhapus and tiket_terhapus and slot_kembali:
        print("\nHASIL: ROLLBACK BERHASIL!")
    else:
        print("\nHASIL: ROLLBACK GAGAL!")

finally:
    connection.close()
