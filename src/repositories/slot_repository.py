
from database.connection import get_connection


class SlotRepository:

    # CREATE
    def tambah_slot(self, nomor_slot, jenis_slot, connection=None):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO slot_parkir (nomor_slot, jenis_slot)
                VALUES (?, ?)
            """, (nomor_slot, jenis_slot))

            if buat_koneksi_sendiri:
                connection.commit()

            return cursor.lastrowid

        finally:
            if buat_koneksi_sendiri:
                connection.close()

    # READ: Semua slot
    def ambil_semua_slot(self, connection=None):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT * FROM slot_parkir
                ORDER BY nomor_slot
            """)

            return [dict(row) for row in cursor.fetchall()]

        finally:
            if buat_koneksi_sendiri:
                connection.close()

    # READ: Cari slot berdasarkan nomor
    def cari_slot(self, nomor_slot, connection=None):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT * FROM slot_parkir
                WHERE nomor_slot = ?
            """, (nomor_slot,))

            row = cursor.fetchone()

            return dict(row) if row else None

        finally:
            if buat_koneksi_sendiri:
                connection.close()

    # UPDATE: Status slot
    def ubah_status_slot(self, nomor_slot, status, connection=None):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE slot_parkir
                SET status = ?
                WHERE nomor_slot = ?
            """, (status, nomor_slot))

            if buat_koneksi_sendiri:
                connection.commit()

            return cursor.rowcount > 0

        finally:
            if buat_koneksi_sendiri:
                connection.close()

    # DELETE
    def hapus_slot(self, nomor_slot, connection=None):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM slot_parkir
                WHERE nomor_slot = ?
            """, (nomor_slot,))

            if buat_koneksi_sendiri:
                connection.commit()

            return cursor.rowcount > 0

        finally:
            if buat_koneksi_sendiri:
                connection.close()
