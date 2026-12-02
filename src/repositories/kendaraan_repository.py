
from database.connection import get_connection


class KendaraanRepository:

    # CREATE
    def tambah_kendaraan(
        self,
        plat_nomor,
        jenis_kendaraan,
        tarif_per_jam,
        connection=None
    ):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO kendaraan
                (plat_nomor, jenis_kendaraan, tarif_per_jam)
                VALUES (?, ?, ?)
            """, (plat_nomor, jenis_kendaraan, tarif_per_jam))

            if buat_koneksi_sendiri:
                connection.commit()

            return cursor.lastrowid

        finally:
            if buat_koneksi_sendiri:
                connection.close()

    # READ: Semua kendaraan
    def ambil_semua_kendaraan(self, connection=None):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT * FROM kendaraan
                ORDER BY id_kendaraan
            """)

            return [dict(row) for row in cursor.fetchall()]

        finally:
            if buat_koneksi_sendiri:
                connection.close()

    # READ: Cari berdasarkan plat nomor
    def cari_kendaraan(self, plat_nomor, connection=None):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT * FROM kendaraan
                WHERE plat_nomor = ?
            """, (plat_nomor,))

            row = cursor.fetchone()

            return dict(row) if row else None

        finally:
            if buat_koneksi_sendiri:
                connection.close()

    # UPDATE
    def ubah_kendaraan(
        self,
        plat_nomor,
        jenis_kendaraan,
        tarif_per_jam,
        connection=None
    ):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE kendaraan
                SET jenis_kendaraan = ?, tarif_per_jam = ?
                WHERE plat_nomor = ?
            """, (jenis_kendaraan, tarif_per_jam, plat_nomor))

            if buat_koneksi_sendiri:
                connection.commit()

            return cursor.rowcount > 0

        finally:
            if buat_koneksi_sendiri:
                connection.close()

    # DELETE
    def hapus_kendaraan(self, plat_nomor, connection=None):
        buat_koneksi_sendiri = connection is None

        if buat_koneksi_sendiri:
            connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM kendaraan
                WHERE plat_nomor = ?
            """, (plat_nomor,))

            if buat_koneksi_sendiri:
                connection.commit()

            return cursor.rowcount > 0

        finally:
            if buat_koneksi_sendiri:
                connection.close()
