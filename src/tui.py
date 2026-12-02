
import time

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.live import Live
from rich.align import Align
from rich.text import Text
from rich import box

from gedung_parkir import Motor, Mobil, MobilListrik, GedungParkir
from exception import ParkirError, ParkirPenuhError
from services.parkir_service import ParkirService


console = Console()


class AplikasiParkir:
    def __init__(self):
        self.gedung = GedungParkir("Gedung Parkir Otomatis")
        self.gedung.tambah_lantai(2)
        self.service = ParkirService(self.gedung)
        self.console = console

    def tampilkan_header(self):
        judul = Text(
            "GEDUNG PARKIR OTOMATIS",
            style="bold white",
            justify="center"
        )
        subjudul = Text(
            "SMART PARKING MANAGEMENT SYSTEM",
            style="cyan",
            justify="center"
        )

        isi = Text()
        isi.append(judul)
        isi.append("\n")
        isi.append(subjudul)

        self.console.print(
            Panel(
                Align.center(isi),
                border_style="cyan",
                box=box.DOUBLE,
                padding=(1, 2),
                expand=True
            )
        )

    def cari_tiket_slot(self, slot):
        for tiket in self.gedung.daftar_tiket:
            if tiket.slot is slot and tiket.waktu_keluar is None:
                return tiket
        return None

    def tampilkan_area_parkir(self):
        self.console.print("\n[bold cyan]DENAH AREA PARKIR[/bold cyan]")

        for lantai in self.gedung.daftar_lantai:
            self.console.print(
                f"\n[bold yellow]LANTAI {lantai.nomor_lantai}[/bold yellow]"
            )

            area = Table.grid(expand=True, padding=(0, 1))

            for _ in range(3):
                area.add_column(ratio=1, justify="center")

            daftar_petak = []

            for slot in lantai.daftar_slot:
                tiket = self.cari_tiket_slot(slot)

                if tiket:
                    kendaraan = tiket.kendaraan

                    if isinstance(kendaraan, MobilListrik):
                        ikon = "🚙"
                    elif isinstance(kendaraan, Motor):
                        ikon = "🏍️"
                    else:
                        ikon = "🚗"

                    isi = (
                        f"\n{ikon}\n"
                        f"[bold green]{kendaraan.plat_nomor}[/bold green]\n"
                        "[red]TERISI[/red]"
                    )
                    warna = "green"

                else:
                    isi = (
                        "\n🅿️\n"
                        "[dim]BELUM TERISI[/dim]\n"
                        "[green]KOSONG[/green]"
                    )
                    warna = "cyan"

                daftar_petak.append(
                    Panel(
                        Align.center(isi),
                        title=f"[bold white]{slot.nomor_slot}[/bold white]",
                        border_style=warna,
                        box=box.SQUARE,
                        height=10,
                        padding=(1, 1),
                        expand=True
                    )
                )

            for i in range(0, len(daftar_petak), 3):
                baris = daftar_petak[i:i + 3]

                while len(baris) < 3:
                    baris.append("")

                area.add_row(*baris)

            self.console.print(area)

    def animasikan_kendaraan(self, ikon, slot, arah="masuk"):
        nomor_lantai = None

        for lantai in self.gedung.daftar_lantai:
            if slot in lantai.daftar_slot:
                nomor_lantai = lantai.nomor_lantai
                break

        lebar_panel = self.console.size.width
        lebar_jalan = max(30, lebar_panel - 4)
        posisi_tengah = lebar_jalan // 2

        if arah == "masuk":
            judul = f"LANTAI {nomor_lantai}"
            pesan = f"KENDARAAN MENUJU PETAK {slot.nomor_slot}"
            posisi = range(lebar_jalan - 2, posisi_tengah, -1)
        else:
            judul = f"LANTAI {nomor_lantai}"
            pesan = f"KENDARAAN KELUAR DARI PETAK {slot.nomor_slot}"
            posisi = range(posisi_tengah, -2, -1)

        with Live(console=self.console, refresh_per_second=30) as live:
            for i in posisi:
                jalan = Text()
                jalan.append(" " * max(0, i))
                jalan.append(ikon, style="bold")

                sisa = max(0, lebar_jalan - max(0, i) - 2)
                jalan.append(" " * sisa)
                jalan.append("\n")
                jalan.append("━" * lebar_jalan, style="dim")

                live.update(
                    Panel(
                        jalan,
                        title=judul,
                        subtitle=pesan,
                        border_style="cyan",
                        width=lebar_panel,
                        padding=(1, 1),
                        expand=False
                    )
                )

                time.sleep(0.06)

            if arah == "keluar":
                live.update(
                    Panel(
                        Text(" " * lebar_jalan + "\n" + "━" * lebar_jalan),
                        title=judul,
                        subtitle="KENDARAAN TELAH KELUAR",
                        border_style="green",
                        width=lebar_panel,
                        padding=(1, 1),
                        expand=False
                    )
                )
                time.sleep(0.3)

        if arah == "masuk":
            self.console.print(
                f"[green]Kendaraan berhenti di tengah menuju petak {slot.nomor_slot}.[/green]"
            )
        else:
            self.console.print(
                "[green]Kendaraan berhasil meninggalkan area parkir.[/green]"
            )

    def buat_kendaraan(self, pilihan, plat):
        pilihan = pilihan.strip().lower()

        if pilihan in ("1", "motor"):
            return Motor(plat), "🏍️"

        elif pilihan in ("2", "mobil"):
            return Mobil(plat), "🚗"

        elif pilihan in ("3", "mobil listrik", "mobillistrik"):
            return MobilListrik(plat), "🚙"

        raise ValueError("Pilihan jenis kendaraan tidak valid.")

    def parkir_kendaraan(self):
        self.console.print("\n[bold cyan]PARKIR KENDARAAN[/bold cyan]")
        self.console.print("1. Motor")
        self.console.print("2. Mobil")
        self.console.print("3. Mobil Listrik")

        pilihan = self.console.input("\nPilih jenis kendaraan: ")
        plat = self.console.input("Masukkan plat nomor: ").strip()

        try:
            kendaraan, ikon = self.buat_kendaraan(pilihan, plat)

            waktu_masuk = int(
                self.console.input("Masukkan waktu masuk (jam): ")
            )

            # Simpan melalui Service agar data masuk ke SQLite.
            tiket = self.service.parkir(kendaraan, waktu_masuk)

            if tiket is None:
                raise ParkirPenuhError(
                    "Tidak ada slot parkir yang tersedia",
                    plat_nomor=plat
                )

            self.animasikan_kendaraan(ikon, tiket.slot, "masuk")

            self.console.print(
                Panel(
                    f"[green]Kendaraan berhasil parkir![/green]\n"
                    f"Plat Nomor : {plat}\n"
                    f"Nomor Slot : {tiket.slot.nomor_slot}\n"
                    f"ID Tiket   : {tiket.id_tiket}",
                    title="PARKIR BERHASIL",
                    border_style="green",
                    padding=(1, 2),
                    expand=False
                )
            )

            self.tampilkan_area_parkir()

        except ParkirError as error:
            self.console.print(
                f"\n[bold red]Gagal: {error}[/bold red]"
            )

        except (ValueError, TypeError) as error:
            self.console.print(
                f"\n[bold red]Gagal: {error}[/bold red]"
            )

        except Exception as error:
            self.console.print(
                f"\n[bold red]Terjadi kesalahan database/aplikasi: {error}[/bold red]"
            )

    def tampilkan_tiket(self):
        tabel = Table(
            title="DAFTAR TIKET PARKIR",
            box=box.ROUNDED,
            expand=True
        )

        tabel.add_column("ID TIKET", justify="center")
        tabel.add_column("PLAT NOMOR", justify="center")
        tabel.add_column("JENIS", justify="center")
        tabel.add_column("SLOT", justify="center")
        tabel.add_column("STATUS", justify="center")

        try:
            # Membaca semua tiket dari SQLite,
            # termasuk tiket yang sudah selesai.
            daftar_tiket = self.service.ambil_semua_tiket()

            if not daftar_tiket:
                tabel.add_row("-", "Belum ada data", "-", "-", "-")

            else:
                for tiket in daftar_tiket:
                    status = (
                        "[green]AKTIF[/green]"
                        if tiket["waktu_keluar"] is None
                        else "[red]SELESAI[/red]"
                    )

                    tabel.add_row(
                        str(tiket["id_tiket"]),
                        tiket["plat_nomor"],
                        tiket["jenis_kendaraan"],
                        tiket["nomor_slot"],
                        status
                    )

            self.console.print(tabel)

        except Exception as error:
            self.console.print(
                f"[bold red]Gagal membaca tiket: {error}[/bold red]"
            )

    def kendaraan_keluar(self):
        self.console.print("\n[bold cyan]KENDARAAN KELUAR[/bold cyan]")

        id_tiket = self.console.input("Masukkan ID tiket: ").strip()

        tiket = next(
            (
                t for t in self.gedung.daftar_tiket
                if str(t.id_tiket) == id_tiket
                and t.waktu_keluar is None
            ),
            None
        )

        if tiket is None:
            self.console.print(
                "[red]Tiket tidak ditemukan atau sudah digunakan![/red]"
            )
            return

        try:
            waktu_keluar = int(
                self.console.input("Masukkan waktu keluar (jam): ")
            )

            if isinstance(tiket.kendaraan, MobilListrik):
                ikon = "🚙"
            elif isinstance(tiket.kendaraan, Motor):
                ikon = "🏍️"
            else:
                ikon = "🚗"

            # Proses keluar melalui Service agar SQLite ikut diperbarui.
            biaya = self.service.keluar(tiket.id_tiket, waktu_keluar)

            self.animasikan_kendaraan(ikon, tiket.slot, "keluar")

            self.console.print(
                Panel(
                    f"[green]Kendaraan berhasil keluar![/green]\n"
                    f"ID Tiket : {id_tiket}\n"
                    f"Slot     : {tiket.slot.nomor_slot}\n"
                    f"Biaya    : Rp {biaya:,}",
                    title="TRANSAKSI SELESAI",
                    border_style="green",
                    padding=(1, 2),
                    expand=False
                )
            )

            self.tampilkan_area_parkir()

        except (ParkirError, ValueError, TypeError) as error:
            self.console.print(f"[red]Gagal: {error}[/red]")

        except Exception as error:
            self.console.print(
                f"[bold red]Terjadi kesalahan database/aplikasi: {error}[/bold red]"
            )

    def tampilkan_statistik(self):
        total_slot = 0
        slot_kosong = 0

        for lantai in self.gedung.daftar_lantai:
            for slot in lantai.daftar_slot:
                total_slot += 1

                if slot.tersedia():
                    slot_kosong += 1

        slot_terisi = total_slot - slot_kosong

        try:
            total_tiket = len(self.service.ambil_semua_tiket())
        except Exception:
            total_tiket = 0

        tabel = Table(
            title="STATISTIK GEDUNG PARKIR OTOMATIS",
            box=box.ROUNDED,
            expand=True
        )

        tabel.add_column("KETERANGAN")
        tabel.add_column("JUMLAH", justify="center")

        tabel.add_row("Total Slot", str(total_slot))
        tabel.add_row("Slot Terisi", str(slot_terisi))
        tabel.add_row("Slot Kosong", str(slot_kosong))
        tabel.add_row("Total Tiket", str(total_tiket))

        self.console.print(tabel)

    def menu_utama(self):
        while True:
            self.console.clear()
            self.tampilkan_header()
            self.tampilkan_statistik()
            self.tampilkan_area_parkir()

            menu = Table(
                title="MENU UTAMA",
                box=box.DOUBLE,
                expand=True
            )

            menu.add_column("PILIHAN", justify="center")
            menu.add_column("FITUR")

            menu.add_row("1", "Parkir Kendaraan")
            menu.add_row("2", "Lihat Tiket Parkir")
            menu.add_row("3", "Kendaraan Keluar")
            menu.add_row("4", "Statistik Parkir")
            menu.add_row("0", "Keluar Program")

            self.console.print(menu)

            pilihan = self.console.input(
                "\n[bold yellow]Pilih menu: [/bold yellow]"
            )

            self.console.clear()

            if pilihan == "1":
                self.parkir_kendaraan()

            elif pilihan == "2":
                self.tampilkan_tiket()

            elif pilihan == "3":
                self.kendaraan_keluar()

            elif pilihan == "4":
                self.tampilkan_statistik()

            elif pilihan == "0":
                self.console.print(
                    Panel(
                        "[bold green]Terima kasih telah menggunakan "
                        "Gedung Parkir Otomatis![/bold green]",
                        border_style="green",
                        expand=False
                    )
                )
                break

            else:
                self.console.print("[red]Pilihan menu tidak valid![/red]")

            self.console.input(
                "\nTekan ENTER untuk kembali ke menu..."
            )


if __name__ == "__main__":
    try:
        aplikasi = AplikasiParkir()
        aplikasi.menu_utama()

    except Exception as error:
        console.print(
            f"\n[bold red]Aplikasi gagal dijalankan: {error}[/bold red]"
        )
