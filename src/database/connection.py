
import sqlite3
from pathlib import Path


# Lokasi folder project
BASE_DIR = Path(__file__).resolve().parents[2]

# Lokasi database
DATABASE_DIR = BASE_DIR / "database"
DATABASE_DIR.mkdir(exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "parkir.db"


def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    # Mengaktifkan foreign key
    connection.execute("PRAGMA foreign_keys = ON")

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    # ==================================
    # TABEL KENDARAAN
    # ==================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS kendaraan (
            id_kendaraan INTEGER PRIMARY KEY AUTOINCREMENT,
            plat_nomor TEXT NOT NULL UNIQUE,
            jenis_kendaraan TEXT NOT NULL,
            tarif_per_jam INTEGER NOT NULL
        )
    """)

    # ==================================
    # TABEL SLOT PARKIR
    # ==================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS slot_parkir (
            id_slot INTEGER PRIMARY KEY AUTOINCREMENT,
            nomor_slot TEXT NOT NULL UNIQUE,
            jenis_slot TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'KOSONG'
        )
    """)

    # ==================================
    # TABEL TIKET PARKIR
    # ==================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tiket_parkir (
            id_tiket INTEGER PRIMARY KEY,
            id_kendaraan INTEGER NOT NULL,
            id_slot INTEGER NOT NULL,
            waktu_masuk INTEGER NOT NULL,
            waktu_keluar INTEGER,
            total_biaya INTEGER DEFAULT 0,

            FOREIGN KEY (id_kendaraan)
                REFERENCES kendaraan(id_kendaraan),

            FOREIGN KEY (id_slot)
                REFERENCES slot_parkir(id_slot)
        )
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":

    initialize_database()

    print("Database berhasil dibuat!")
    print(f"Lokasi database: {DATABASE_PATH}")
