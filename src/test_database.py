
from repositories.kendaraan_repository import KendaraanRepository
from repositories.slot_repository import SlotRepository
from repositories.tiket_repository import TiketRepository


kendaraan_repo = KendaraanRepository()
slot_repo = SlotRepository()
tiket_repo = TiketRepository()


print("\n========== DATA KENDARAAN ==========")
for data in kendaraan_repo.ambil_semua_kendaraan():
    print(data)


print("\n========== DATA SLOT PARKIR ==========")
for data in slot_repo.ambil_semua_slot():
    print(data)


print("\n========== DATA TIKET PARKIR ==========")
for data in tiket_repo.ambil_semua_tiket():
    print(data)


print("\n========== TEST CREATE ==========")

try:
    id_baru = kendaraan_repo.tambah_kendaraan(
        "TEST999",
        "Motor",
        2000
    )
    print("CREATE berhasil!")
    print("ID kendaraan baru:", id_baru)

except Exception as error:
    print("CREATE gagal:", error)


print("\n========== TEST UPDATE ==========")

try:
    berhasil = slot_repo.ubah_status_slot(
        "M11",
        "TERISI"
    )

    print("UPDATE berhasil!" if berhasil else "UPDATE gagal!")

except Exception as error:
    print("UPDATE gagal:", error)


print("\n========== TEST DELETE ==========")

try:
    berhasil = kendaraan_repo.hapus_kendaraan("TEST999")

    print("DELETE berhasil!" if berhasil else "DELETE gagal!")

except Exception as error:
    print("DELETE gagal:", error)


print("\n========== TEST SELESAI ==========")

print("\n========== RESET STATUS SLOT ==========")

slot_repo.ubah_status_slot("M11", "KOSONG")

print("Status slot M11 dikembalikan menjadi KOSONG.")