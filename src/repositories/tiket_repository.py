
from database.connection import get_connection


class TiketRepository:

    # CREATE
    def tambah_tiket(
        self,
        id_tiket,
        id_kendaraan,
        id_slot,
        waktu_masuk,
        connection=None
    ):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO tiket_parkir
                (id_tiket, id_kendaraan, id_slot, waktu_masuk)
                VALUES (?, ?, ?, ?)
            """, (
                id_tiket,
                id_kendaraan,
                id_slot,
                waktu_masuk
            ))

            if buat_koneksi_sendiri:
                connection.commit()

            return cursor.lastrowid

        finally:
            if buat_koneksi_sendiri:
                connection.close()

    # READ: Semua tiket beserta kendaraan dan slot
    def ambil_semua_tiket(self, connection=None):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    t.id_tiket,
                    k.plat_nomor,
                    k.jenis_kendaraan,
                    s.nomor_slot,
                    t.waktu_masuk,
                    t.waktu_keluar,
                    t.total_biaya
                FROM tiket_parkir t
                JOIN kendaraan k
                    ON t.id_kendaraan = k.id_kendaraan
                JOIN slot_parkir s
                    ON t.id_slot = s.id_slot
                ORDER BY t.id_tiket
            """)

            return [dict(row) for row in cursor.fetchall()]

        finally:
            if buat_koneksi_sendiri:
                connection.close()

    # READ: Cari tiket berdasarkan ID
    def cari_tiket(self, id_tiket, connection=None):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    t.id_tiket,
                    k.plat_nomor,
                    k.jenis_kendaraan,
                    s.nomor_slot,
                    t.waktu_masuk,
                    t.waktu_keluar,
                    t.total_biaya
                FROM tiket_parkir t
                JOIN kendaraan k
                    ON t.id_kendaraan = k.id_kendaraan
                JOIN slot_parkir s
                    ON t.id_slot = s.id_slot
                WHERE t.id_tiket = ?
            """, (id_tiket,))

            row = cursor.fetchone()

            return dict(row) if row else None

        finally:
            if buat_koneksi_sendiri:
                connection.close()

    # UPDATE: Menyelesaikan tiket
    def selesaikan_tiket(
        self,
        id_tiket,
        waktu_keluar,
        total_biaya,
        connection=None
    ):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE tiket_parkir
                SET waktu_keluar = ?, total_biaya = ?
                WHERE id_tiket = ?
                AND waktu_keluar IS NULL
            """, (
                waktu_keluar,
                total_biaya,
                id_tiket
            ))

            if buat_koneksi_sendiri:
                connection.commit()

            return cursor.rowcount > 0

        finally:
            if buat_koneksi_sendiri:
                connection.close()

    # DELETE
    def hapus_tiket(self, id_tiket, connection=None):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM tiket_parkir
                WHERE id_tiket = ?
            """, (id_tiket,))

            if buat_koneksi_sendiri:
                connection.commit()

            return cursor.rowcount > 0

        finally:
            if buat_koneksi_sendiri:
                connection.close()
