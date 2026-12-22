# GedungParkirPrimakara
## 1. Identitas Kelompok
3
 Kelompok Photography

Sistem Manajemen Gedung Parkir Primakara

Anggota Kelompok:

| No. | Nama Anggota | NIM |
|---|---|---|
| 1 | Ida Ayu Rai Sukraeni | 2501020071 |
| 2 | Rita Anisa Ulirrohma | 2501020059 |
| 3 | Made Diandra Maharani | 2501020083 |
| 4 | Sydney Metaliana Dos Santos Narciso | 2501020087 |


## 2. Deskripsi Sistem
Sistem Manajemen Gedung Parkir Primakara adalah aplikasi berbasis teks (TUI / konsol) berorientasi objek yang dibangun menggunakan Python untuk mengelola operasional gedung parkir bertingkat secara terstruktur.

Sistem ini mencakup pengelolaan hierarki jenis kendaraan beserta tarif per jamnya (`Motor` Rp2.000/jam, `Mobil` Rp5.000/jam, dan `MobilListrik` Rp7.000/jam), manajemen lantai (`LantaiParkir`) dan kapasitas slot (`SlotParkir`), pencatatan tiket masuk dan keluar (`TiketParkir`), serta perhitungan biaya parkir dengan durasi minimal 1 jam melalui method `hitung_durasi()` dan `hitung_total()`. Seluruh aturan bisnis dan validasi input ditegakkan melalui hierarki custom exception (`ParkirError`) yang menyimpan detail konteks kesalahan pada atribut `context`, serta dilengkapi antarmuka terminal berbasis `rich` (`src/tui.py`), lapisan data/repository/service, dan skenario pengujian (`src/main.py`).

---


## 3. Tabel Aturan Bisnis
| Aturan Bisnis | Class/Method yang Menegakkan | Exception yang Dimunculkan |
| :--- | :--- | :--- |
| Plat nomor kendaraan wajib bertipe str dan memiliki panjang minimal 3 karakter setelah melalui validasi_plat(). | Kendaraan.plat_nomor (setter) & Kendaraan.validasi_plat() | PlatNomorTidakValidError |
| Tarif parkir per jam wajib berupa angka (int/float, bukan bool) dan bernilai positif (> 0). | Kendaraan.tarif_per_jam (setter) | TarifTidakValidError |
| Jenis slot parkir yang didaftarkan hanya boleh bernilai "Motor" atau "Mobil". | SlotParkir.jenis_slot (setter) | JenisSlotTidakValidError |
| Slot parkir yang sudah terisi tidak dapat ditempati kendaraan lain, dan gedung tidak dapat menerima kendaraan jika seluruh slot untuk jenis tersebut penuh. | SlotParkir.tersedia(), SlotParkir.tempati(), LantaiParkir.cari_slot_kosong(), GedungParkir.parkir() | ParkirPenuhError |
| Kendaraan hanya dapat menempati slot parkir yang sesuai dengan jenisnya (Motor di slot "Motor", Mobil/MobilListrik di slot "Mobil"). | SlotParkir.cocok() & SlotParkir.tempati() | JenisSlotTidakSesuaiError |
| Objek yang masuk ke sistem parkir harus merupakan turunan dari abstract class Kendaraan (Motor, Mobil, atau MobilListrik). | GedungParkir.parkir() | KendaraanTidakDidukungError |
| Kendaraan dengan jenis dan plat nomor yang sama tidak dapat masuk apabila masih memiliki tiket parkir aktif (waktu_keluar is None). | Kendaraan.__eq__() & GedungParkir.parkir() | KendaraanSudahParkirError |
| Proses keluar parkir hanya dapat diproses menggunakan id_tiket yang terdaftar di daftar_tiket gedung parkir. | GedungParkir.keluar() | TiketTidakDitemukanError |
| Tiket yang sudah memiliki catatan waktu_keluar tidak dapat digunakan kembali untuk proses keluar. | GedungParkir.keluar() | TiketSudahKeluarError |
| Waktu masuk tidak boleh negatif (< 0) dan waktu keluar tidak boleh lebih kecil dari waktu masuk (waktu_keluar < waktu_masuk). | TiketParkir.__init__(), GedungParkir.parkir(), GedungParkir.keluar() | WaktuTidakValidError |
---


## 4. UML Class Diagram & Relasi

### Daftar Class dan Tanggung Jawab

| Nama Class | Modul | Tanggung Jawab Utama |
| :--- | :--- | :--- |
| `Kendaraan` (Abstract) | `src/gedung_parkir.py` | Menyimpan atribut umum kendaraan (`plat_nomor`, `tarif_per_jam`), memvalidasi format plat nomor, membandingkan kesamaan objek (`__eq__`), serta mendefinisikan kerangka jenis kendaraan. |
| `Motor` | `src/gedung_parkir.py` | Subclass `Kendaraan` yang merepresentasikan kendaraan roda dua dengan tarif default Rp2.000/jam. |
| `Mobil` | `src/gedung_parkir.py` | Subclass `Kendaraan` yang merepresentasikan kendaraan mobil reguler dengan tarif default Rp5.000/jam. |
| `MobilListrik` | `src/gedung_parkir.py` | Subclass `Kendaraan` yang merepresentasikan kendaraan mobil listrik dengan tarif default Rp7.000/jam. |
| `SlotParkir` | `src/gedung_parkir.py` | Mengelola status ketersediaan slot (`nomor_slot`, `jenis_slot`), memvalidasi kecocokan jenis kendaraan, serta menempati/mengosongkan slot. |
| `LantaiParkir` | `src/gedung_parkir.py` | Mengelola kumpulan `SlotParkir` pada satu lantai gedung dan mencari slot kosong yang sesuai untuk jenis kendaraan tertentu. |
| `TiketParkir` | `src/gedung_parkir.py` | Mencatat transaksi parkir (`id_tiket`, kendaraan, slot, `waktu_masuk`, `waktu_keluar`), menghitung durasi parkir (minimal 1 jam), dan menghitung total biaya. |
| `GedungParkir` | `src/gedung_parkir.py` | Mengoordinasikan seluruh operasional gedung bertingkat: manajemen lantai, validasi kendaraan masuk (`parkir()`), dan pemrosesan kendaraan keluar (`keluar()`). |
| `ParkirError` & Turunannya | `src/exception.py` | Menangani seluruh pelanggaran aturan bisnis dan validasi input dengan menyimpan konteks kesalahan pada atribut `context`. |
| Database, Repository & Service | `src/database/`, `src/repositories/`, `src/services/` | Mengelola koneksi/skema database, akses data, dan alur layanan sistem parkir. |
| Antarmuka TUI | `src/tui.py` | Menyajikan tampilan interaktif berbasis terminal menggunakan `rich` (panel, tabel kapasitas slot, status kendaraan, dan pesan error). |

### Hubungan Antar-Class
- *Inheritance (Pewarisan):* `Motor`, `Mobil`, dan `MobilListrik` mewarisi abstract class `Kendaraan`. Seluruh custom exception (`PlatNomorTidakValidError`, `TarifTidakValidError`, `ParkirPenuhError`, dll.) mewarisi `ParkirError` (turunan `Exception`).
- *Composition (Komposisi):* `GedungParkir` memiliki daftar `LantaiParkir`, dan setiap `LantaiParkir` memiliki daftar `SlotParkir` sebagai bagian penyusun struktur gedung.
- *Aggregation & Association (Agregasi & Asosiasi):* `SlotParkir` menampung referensi objek `Kendaraan` saat terisi; `TiketParkir` berasosiasi dengan satu `Kendaraan` dan satu `SlotParkir`; `GedungParkir` menyimpan riwayat `TiketParkir` pada `daftar_tiket`.
- *Dependency (Ketergantungan):* `GedungParkir`, `LantaiParkir`, `SlotParkir`, `Kendaraan`, dan `TiketParkir` bergantung pada kelas-kelas exception di `src/exception.py` untuk validasi, sementara `src/tui.py` bergantung pada `src/gedung_parkir.py` dan `src/exception.py` untuk menjalankan interaksi pengguna.

### UML Class Diagram
![Class Diagram](docs/class-diagram.png)

---


## 5. Daftar Custom Exception
Seluruh custom exception mewarisi ParkirError (turunan Exception) yang menyimpan pesan kesalahan (message) dan informasi konteks dinamis dalam atribut context (dict), lalu memformat tampilannya melalui method __str__().

| Nama Exception | Class Induk | Atribut Konteks (context) | Kapan Dimunculkan | Method yang Memunculkan | Cara Program Menanganinya |
| :--- | :--- | :--- | :--- | :--- | :--- |
| ParkirError | Exception | context (dict dinamis yang diterima lewat parameter kwargs) | Sebagai base exception untuk seluruh kesalahan pada domain sistem parkir. | Seluruh method validasi dan transaksi parkir | Ditangkap oleh fungsi jalankan_skenario() pada blok try-except ParkirError as error untuk mencetak "Gagal:" beserta detail konteks dari __str__(). |
| PlatNomorTidakValidError | ParkirError | plat_nomor | Ketika validasi_plat() mengembalikan False (bukan str atau panjang karakter setelah .strip() kurang dari 3). | Kendaraan.plat_nomor (setter) | Menggagalkan inisialisasi objek Kendaraan dan mencetak "Gagal: Plat nomor tidak valid (plat_nomor=...)". |
| TarifTidakValidError | ParkirError | tarif, plat_nomor | Ketika tarif_per_jam bukan int/float, bertipe bool, atau bernilai <= 0. | Kendaraan.tarif_per_jam (setter) | Menggagalkan perubahan/pengaturan tarif dan mencetak "Gagal: Tarif harus berupa angka positif (tarif=..., plat_nomor=...)". |
| JenisSlotTidakValidError | ParkirError | jenis_slot, nomor_slot | Ketika nilai jenis_slot bukan "Motor" maupun "Mobil". | SlotParkir.jenis_slot (setter) | Menggagalkan pembuatan objek SlotParkir dan mencetak "Gagal: Jenis slot tidak valid (jenis_slot=..., nomor_slot=...)". |
| ParkirPenuhError | ParkirError | nomor_slot (pada SlotParkir) atau plat_nomor (pada GedungParkir) | Ketika tersedia() bernilai False pada slot spesifik atau cari_slot_kosong() mengembalikan None di semua lantai. | SlotParkir.tempati(), GedungParkir.parkir() | Membatalkan proses parkir masuk, tidak membuat TiketParkir baru, dan mencetak pesan kapasitas penuh. |
| JenisSlotTidakSesuaiError | ParkirError | jenis_slot, jenis_kendaraan, plat_nomor | Ketika method cocok() mengembalikan False (misal Mobil masuk ke slot "Motor"). | SlotParkir.tempati() | Menolak pengisian slot (self.__kendaraan tetap None) dan mencetak ketidaksesuaian jenis slot dan kendaraan. |
| KendaraanTidakDidukungError | ParkirError | kendaraan | Ketika parameter kendaraan bukan instance dari Kendaraan atau bukan subclass yang didukung. | GedungParkir.parkir() | Menghentikan proses parkir sebelum pencarian slot dan mencetak nama tipe objek yang ditolak. |
| KendaraanSudahParkirError | ParkirError | plat_nomor | Ketika ditemukan tiket aktif (waktu_keluar is None) dengan objek kendaraan yang sama (tiket_aktif.kendaraan == kendaraan). | GedungParkir.parkir() | Mencegah penerbitan tiket ganda dan memberi informasi bahwa kendaraan masih memiliki tiket parkir aktif. |
| TiketTidakDitemukanError | ParkirError | id_tiket | Ketika id_tiket yang diinput saat keluar tidak cocok dengan data mana pun di daftar_tiket. | GedungParkir.keluar() | Membatalkan transaksi keluar serta pengosongan slot, lalu mencetak id_tiket yang tidak ditemukan. |
| TiketSudahKeluarError | ParkirError | id_tiket | Ketika tiket yang diproses untuk keluar sudah memiliki nilai waktu_keluar (is not None). | GedungParkir.keluar() | Menolak perhitungan biaya ulang dan memberi informasi bahwa tiket tersebut sudah digunakan untuk keluar. |
| WaktuTidakValidError | ParkirError | waktu_masuk (dan waktu_keluar saat keluar) | Ketika waktu_masuk bukan angka/negatif, atau waktu_keluar bukan angka/lebih kecil dari waktu_masuk. | TiketParkir.__init__(), GedungParkir.parkir(), GedungParkir.keluar() | Menggagalkan pembuatan tiket atau proses keluar sehingga status slot tidak dikosongkan. |

## 6. Struktur Database
Struktur data berikut merepresentasikan rancangan tabel untuk menyimpan status slot parkir per lantai dan riwayat transaksi tiket masuk-keluar:

### Tabel `slot_parkir`
| Kolom | Tipe Data | Keterangan |
| :--- | :--- | :--- |
| `nomor_slot` | `VARCHAR(10)` (PK) | Kode unik slot parkir |
| `lantai` | `INT` | Nomor lantai gedung |
| `jenis_slot` | `VARCHAR(10)` | Kategori slot (`Motor` atau `Mobil`) |
| `status_terisi` | `BOOLEAN` | Status ketersediaan slot |

### Tabel `tiket_parkir`
| Kolom | Tipe Data | Keterangan |
| :--- | :--- | :--- |
| `id_tiket` | `INT` (PK) | ID unik tiket parkir |
| `plat_nomor` | `VARCHAR(15)` | Plat nomor kendaraan |
| `jenis_kendaraan` | `VARCHAR(20)` | Jenis kendaraan (`Motor`, `Mobil`, `MobilListrik`) |
| `nomor_slot` | `VARCHAR(10)` (FK) | Referensi ke `slot_parkir.nomor_slot` |
| `tarif_per_jam` | `INT` | Tarif parkir per jam kendaraan |
| `waktu_masuk` | `INT` | Waktu masuk parkir |
| `waktu_keluar` | `INT` | Waktu keluar parkir (`NULL` jika masih parkir) |
| `total_biaya` | `INT` | Total biaya parkir |

---

## 7. Daftar Fitur dan Screenshot

### Daftar Fitur
- Pengelolaan lantai (`LantaiParkir`) dan slot parkir (`SlotParkir`) berdasarkan jenis kendaraan (`Motor` dan `Mobil`).
- Hierarki kendaraan (`Motor` Rp2.000/jam, `Mobil` Rp5.000/jam, `MobilListrik` Rp7.000/jam) dengan validasi plat nomor dan tarif.
- Pencatatan tiket masuk dan keluar (`TiketParkir`) serta perhitungan durasi (minimal 1 jam) dan total biaya.
- Penanganan aturan bisnis dan error menggunakan hierarki custom exception (`ParkirError`).
- Antarmuka TUI berbasis `rich` (`src/tui.py`), lapisan data/repository/service, skenario utama (`src/main.py`), serta pengujian (`src/test_database.py`, `src/test_rollback.py`, `src/test_service_crud.py`).

### Screenshot
![Tampilan TUI](docs/screenshot-tui.png)
![Output Program](docs/screenshot-output.png)

---

## 8. Instalasi dan Menjalankan Program

### Struktur Folder Utama
```text
GedungParkirPrimakara/
├── database/
├── docs/
│   ├── class-diagram.png
│   ├── screenshot-tui.png
│   └── screenshot-output.png
├── src/
│   ├── database/
│   ├── repositories/
│   ├── services/
│   ├── __init__.py
│   ├── exception.py
│   ├── gedung_parkir.py
│   ├── main.py
│   ├── test_database.py
│   ├── test_rollback.py
│   ├── test_service_crud.py
│   └── tui.py
├── .gitignore
├── README.md
└── requirements.txt
```

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
python -m src.tui
```

## 9. Contoh Output Program

```text
========================================
            SKENARIO BERHASIL
========================================

Nama gedung: Parkir Primakara

--- Proses Kendaraan Masuk ---
Motor berhasil parkir.
Mobil berhasil parkir.
Mobil listrik berhasil parkir.

--- Data Kendaraan ---
Motor: DK1234AB - Rp2000/jam
Mobil: DK5678CD - Rp5000/jam
Mobil listrik: DK9999EF - Rp7000/jam

--- Data Tiket Parkir ---
Tiket motor: 1
Tiket mobil: 2
Tiket mobil listrik: 3

--- Pengujian Kesamaan Kendaraan ---
Objek motor sama: True

========================================
             SKENARIO GAGAL
========================================

--- Plat Nomor Tidak Valid ---
Gagal: Plat nomor tidak valid (plat_nomor=)
Pengujian selesai.

--- Tarif Tidak Valid ---
Gagal: Tarif harus berupa angka positif (tarif=-1000, plat_nomor=DK1234AB)
Pengujian selesai.

--- Jenis Slot Tidak Valid ---
Gagal: Jenis slot tidak valid (jenis_slot=Bus, nomor_slot=X1)
Pengujian selesai.

--- Kendaraan Tidak Didukung ---
Gagal: Objek yang dimasukkan bukan kendaraan yang didukung (kendaraan=str)
Pengujian selesai.

--- Kendaraan Sudah Parkir ---
Gagal: Kendaraan masih memiliki tiket parkir aktif (plat_nomor=DK1234AB)
Pengujian selesai.

--- Jenis Slot Tidak Sesuai ---
Gagal: Jenis kendaraan tidak sesuai dengan slot (jenis_slot=Motor, jenis_kendaraan=Mobil, plat_nomor=DK3333AA)
Pengujian selesai.

--- Waktu Tidak Valid ---
Gagal: Waktu masuk tidak valid (waktu_masuk=-5)
Pengujian selesai.

--- Parkir Penuh ---
Gagal: Tidak ada slot parkir yang tersedia (plat_nomor=DK1113AA)
Pengujian selesai.

--- Tiket Tidak Ditemukan ---
Gagal: Tiket parkir tidak ditemukan (id_tiket=999)
Pengujian selesai.

========================================
         PROSES KENDARAAN KELUAR
========================================
Biaya motor: Rp 4000
Biaya mobil: Rp 15000
Biaya mobil listrik: Rp 28000

--- Tiket Sudah Keluar ---
Gagal: Tiket parkir sudah digunakan untuk keluar (id_tiket=1)
Pengujian selesai.
```

## 10. Pembagian Peran

| No. | Nama Anggota | Tanggung Jawab |
| :--- | :--- | :--- |
| 1 | Ida Ayu Rai Sukraeni | Mengembangkan `src/main.py` dan integrasi program tui serta testing CRUD |
| 2 | Rita Anisa Ulirrohma | Membuat dan memperbarui UML (`docs/class-diagram.png`) |
| 3 | Made Diandra Maharani | Membuat custom exception (`src/exception.py`) |
| 4 | Sydney Metaliana Dos Santos Narciso | Dokumentasi `README.md` |

---

**Repository:** https://github.com/youreizui-svg/GedungParkirOtomatis
