
from database.connection import get_connection

connection = get_connection()
cursor = connection.cursor()

try:
    # Pastikan tiket masih aktif dan slot tujuan tersedia.
    cursor.execute("""
        SELECT t.id_tiket, t.waktu_keluar,
               s.nomor_slot, s.jenis_slot
        FROM tiket_parkir t
        JOIN slot_parkir s ON t.id_slot = s.id_slot
        WHERE t.id_tiket = 10
    """)

    tiket = cursor.fetchone()

    cursor.execute("""
        SELECT id_slot, jenis_slot, status
        FROM slot_parkir
        WHERE nomor_slot = 'M11'
    """)

    slot_tujuan = cursor.fetchone()

    if tiket is None:
        raise Exception("Tiket nomor 10 tidak ditemukan.")

    if tiket["waktu_keluar"] is not None:
        raise Exception("Tiket sudah selesai.")

    if slot_tujuan is None:
        raise Exception("Slot M11 tidak ditemukan.")

    if slot_tujuan["jenis_slot"] != "Motor":
        raise Exception("M11 bukan slot motor.")

    if slot_tujuan["status"] != "KOSONG":
        raise Exception("Slot M11 tidak kosong.")

    # Pindahkan tiket ke slot motor M11.
    cursor.execute("""
        UPDATE tiket_parkir
        SET id_slot = ?
        WHERE id_tiket = ?
          AND waktu_keluar IS NULL
    """, (slot_tujuan["id_slot"], 10))

    if cursor.rowcount != 1:
        raise Exception("Tiket gagal diperbarui.")

    # Perbarui status kedua slot.
    cursor.execute("""
        UPDATE slot_parkir
        SET status = 'KOSONG'
        WHERE nomor_slot = 'C11'
    """)

    cursor.execute("""
        UPDATE slot_parkir
        SET status = 'TERISI'
        WHERE nomor_slot = 'M11'
    """)

    connection.commit()
    print("Tiket nomor 10 berhasil dipindahkan ke M11.")

except Exception as error:
    connection.rollback()
    print("Perbaikan gagal:", error)

finally:
    connection.close()
