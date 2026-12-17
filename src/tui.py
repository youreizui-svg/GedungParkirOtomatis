import time

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.live import Live
from rich.align import Align
from rich.text import Text
from rich.columns import Columns
from rich.theme import Theme
from rich import box

from gedung_parkir import Motor, Mobil, MobilListrik, GedungParkir
from exception import ParkirError, ParkirPenuhError
from services.parkir_service import ParkirService


# ==========================================
# TEMA WARNA APLIKASI - MIDNIGHT CYAN
# ==========================================

tema_parkir = Theme({
    "bright_cyan": "bold #55DDE0",
    "cyan": "#55DDE0",
    "white": "#EAF2F8",
    "bright_white": "bold #FFFFFF",
    "dim": "dim #81909C",
    "green": "#45D483",
    "bright_green": "bold #45D483",
    "red": "#FF6B6B",
    "bright_red": "bold #FF6B6B",
    "yellow": "#F4C95D",
    "bright_yellow": "bold #F4C95D",
})

console = Console(theme=tema_parkir)


class AplikasiParkir:

    def __init__(self):
        self.gedung = GedungParkir("Gedung Parkir Otomatis")
        self.gedung.tambah_lantai(2)
        self.service = ParkirService(self.gedung)
        self.console = console

    # ==========================================
    # HEADER
    # ==========================================

    def tampilkan_header(self):

        judul = Text(
            "GEDUNG PARKIR OTOMATIS",
            style="bold white",
            justify="center"
        )

        subjudul = Text(
            "SMART PARKING MANAGEMENT SYSTEM",
            style="bold cyan",
            justify="center"
        )

        isi = Text()
        isi.append(judul)
        isi.append("\n")
        isi.append(subjudul)

        self.console.print(
            Panel(
                Align.center(isi),
                border_style="bright_cyan",
                box=box.DOUBLE,
                padding=(1, 2),
                expand=True
            )
        )

    # ==========================================
    # PENCARIAN TIKET
    # ==========================================

    def cari_tiket_slot(self, slot):

        for tiket in self.gedung.daftar_tiket:

            if tiket.slot is slot and tiket.waktu_keluar is None:
                return tiket

        return None

    # ==========================================
    # PANEL SLOT PARKIR
    # ==========================================

    def buat_panel_slot(self, slot):

        tiket = self.cari_tiket_slot(slot)

        if tiket:

            kendaraan = tiket.kendaraan

            if isinstance(kendaraan, MobilListrik):
                ikon = "[EV]"
                jenis = "MOBIL LISTRIK"

            elif isinstance(kendaraan, Motor):
                ikon = "[M]"
                jenis = "MOTOR"

            else:
                ikon = "[C]"
                jenis = "MOBIL"

            isi = Text()
            isi.append(f"\n{ikon}\n", style="bold bright_green")
            isi.append(
                f"{kendaraan.plat_nomor}\n",
                style="bold white"
            )
            isi.append(f"{jenis}\n", style="dim")
            isi.append("TERISI", style="bold red")

            warna = "green"
            status = "TERISI"

        else:

            isi = Text()
            isi.append("\n[P]\n", style="bold bright_cyan")
            isi.append("BELUM TERISI\n", style="dim")
            isi.append("KOSONG", style="bold bright_cyan")

            warna = "bright_cyan"
            status = "KOSONG"

        return Panel(
            Align.center(isi, vertical="middle"),
            title=f"[bold white]{slot.nomor_slot}[/bold white]",
            subtitle=f"[{warna}]{status}[/{warna}]",
            border_style=warna,
            box=box.ASCII,
            height=9,
            padding=(1, 2),
            expand=True
        )

    # ==========================================
    # DENAH AREA PARKIR
    # ==========================================

    def tampilkan_area_parkir(self):

        self.console.print(
            "\n[bold bright_cyan]DENAH AREA PARKIR[/bold bright_cyan]"
        )

        for lantai in self.gedung.daftar_lantai:

            self.console.print(
                f"\n[bold bright_yellow]LANTAI {lantai.nomor_lantai}[/bold bright_yellow]"
            )

            daftar_petak = [
                self.buat_panel_slot(slot)
                for slot in lantai.daftar_slot
            ]

            self.console.print(
                Columns(
                    daftar_petak,
                    equal=True,
                    expand=True,
                    padding=(0, 1)
                )
            )

    # ==========================================
    # ANIMASI KENDARAAN
    # ==========================================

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

            posisi = range(
                lebar_jalan - 2,
                posisi_tengah,
                -1
            )

        else:

            judul = f"LANTAI {nomor_lantai}"
            pesan = f"KENDARAAN KELUAR DARI PETAK {slot.nomor_slot}"

            posisi = range(
                posisi_tengah,
                -2,
                -1
            )

        with Live(
            console=self.console,
            refresh_per_second=30
        ) as live:

            for i in posisi:

                jalan = Text()

                jalan.append(" " * max(0, i))
                jalan.append(ikon, style="bold")

                sisa = max(
                    0,
                    lebar_jalan - max(0, i) - 2
                )

                jalan.append(" " * sisa)
                jalan.append("\n")
                jalan.append("━" * lebar_jalan, style="dim")

                live.update(
                    Panel(
                        jalan,
                        title=judul,
                        subtitle=pesan,
                        border_style="bright_cyan",
                        width=lebar_panel,
                        padding=(1, 1),
                        expand=False
                    )
                )

                time.sleep(0.06)

            if arah == "keluar":

                live.update(
                    Panel(
                        Text(
                            " " * lebar_jalan
                            + "\n"
                            + "━" * lebar_jalan
                        ),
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

    # ==========================================
    # MEMBUAT OBJEK KENDARAAN
    # ==========================================

    def buat_kendaraan(self, pilihan, plat):

        pilihan = pilihan.strip().lower()

        if pilihan in ("1", "motor"):
            return Motor(plat), "🏍️"

        elif pilihan in ("2", "mobil"):
            return Mobil(plat), "🚗"

        elif pilihan in ("3", "mobil listrik", "mobillistrik"):
            return MobilListrik(plat), "🚙"

        raise ValueError("Pilihan jenis kendaraan tidak valid.")

    # ==========================================
    # PARKIR KENDARAAN
    # ==========================================

    def parkir_kendaraan(self):

        self.console.print(
            Panel(
                "[bold bright_cyan]PARKIR KENDARAAN[/bold bright_cyan]\n"
                "[1] Motor     [2] Mobil     [3] Mobil Listrik",
                border_style="bright_cyan",
                box=box.ROUNDED,
                expand=False
            )
        )

        pilihan = self.console.input(
            "[bold yellow]Pilih jenis kendaraan: [/bold yellow]"
        )

        plat = self.console.input(
            "[bold yellow]Masukkan plat nomor: [/bold yellow]"
        ).strip()

        try:

            kendaraan, ikon = self.buat_kendaraan(
                pilihan,
                plat
            )

            waktu_masuk = int(
                self.console.input(
                    "[bold yellow]Masukkan waktu masuk (jam): [/bold yellow]"
                )
            )

            tiket = self.service.parkir(
                kendaraan,
                waktu_masuk
            )

            if tiket is None:

                raise ParkirPenuhError(
                    "Tidak ada slot parkir yang tersedia",
                    plat_nomor=plat
                )

            self.animasikan_kendaraan(
                ikon,
                tiket.slot,
                "masuk"
            )

            self.console.print(
                Panel(
                    f"[bold green]Kendaraan berhasil parkir![/bold green]\n\n"
                    f"Plat Nomor : [white]{plat}[/white]\n"
                    f"Nomor Slot : [bright_cyan]{tiket.slot.nomor_slot}[/bright_cyan]\n"
                    f"ID Tiket   : [bright_yellow]{tiket.id_tiket}[/bright_yellow]",
                    title="[bold green]PARKIR BERHASIL[/bold green]",
                    border_style="green",
                    box=box.DOUBLE,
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

    # ==========================================
    # MENAMPILKAN TIKET
    # ==========================================

    def tampilkan_tiket(self):

        tabel = Table(
            title="[bold bright_cyan]DAFTAR TIKET PARKIR[/bold bright_cyan]",
            box=box.ROUNDED,
            border_style="bright_cyan",
            header_style="bold white",
            expand=True
        )

        tabel.add_column(
            "ID TIKET",
            justify="center",
            style="bright_yellow"
        )

        tabel.add_column(
            "PLAT NOMOR",
            justify="center",
            style="bold white"
        )

        tabel.add_column("JENIS", justify="center")

        tabel.add_column(
            "SLOT",
            justify="center",
            style="bright_cyan"
        )

        tabel.add_column(
            "STATUS",
            justify="center"
        )

        try:

            daftar_tiket = self.service.ambil_semua_tiket()

            if not daftar_tiket:

                tabel.add_row(
                    "-",
                    "Belum ada data",
                    "-",
                    "-",
                    "-"
                )

            else:

                for tiket in daftar_tiket:

                    status = (
                        "[bold green]AKTIF[/bold green]"
                        if tiket["waktu_keluar"] is None
                        else "[dim red]SELESAI[/dim red]"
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

    # ==========================================
    # KENDARAAN KELUAR
    # ==========================================

    def kendaraan_keluar(self):

        self.console.print(
            Panel(
                "[bold bright_cyan]KENDARAAN KELUAR[/bold bright_cyan]",
                border_style="bright_cyan",
                expand=False
            )
        )

        id_tiket = self.console.input(
            "[bold yellow]Masukkan ID tiket: [/bold yellow]"
        ).strip()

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
                "[bold red]Tiket tidak ditemukan atau sudah digunakan![/bold red]"
            )

            return

        try:

            waktu_keluar = int(
                self.console.input(
                    "[bold yellow]Masukkan waktu keluar (jam): [/bold yellow]"
                )
            )

            if isinstance(tiket.kendaraan, MobilListrik):
                ikon = "🚙"

            elif isinstance(tiket.kendaraan, Motor):
                ikon = "🏍️"

            else:
                ikon = "🚗"

            biaya = self.service.keluar(
                tiket.id_tiket,
                waktu_keluar
            )

            self.animasikan_kendaraan(
                ikon,
                tiket.slot,
                "keluar"
            )

            self.console.print(
                Panel(
                    f"[bold green]Kendaraan berhasil keluar![/bold green]\n\n"
                    f"ID Tiket : [bright_yellow]{id_tiket}[/bright_yellow]\n"
                    f"Slot     : [bright_cyan]{tiket.slot.nomor_slot}[/bright_cyan]\n"
                    f"Biaya    : [bold green]Rp {biaya:,}[/bold green]",
                    title="[bold green]TRANSAKSI SELESAI[/bold green]",
                    border_style="green",
                    box=box.DOUBLE,
                    padding=(1, 2),
                    expand=False
                )
            )

            self.tampilkan_area_parkir()

        except (ParkirError, ValueError, TypeError) as error:

            self.console.print(
                f"[red]Gagal: {error}[/red]"
            )

        except Exception as error:

            self.console.print(
                f"[bold red]Terjadi kesalahan database/aplikasi: {error}[/bold red]"
            )

    # ==========================================
    # HAPUS TIKET PARKIR
    # ==========================================

    def hapus_tiket(self):

        self.tampilkan_tiket()

        id_tiket = self.console.input(
            "\n[bold yellow]Masukkan ID tiket yang akan dihapus: [/bold yellow]"
        ).strip()

        if not id_tiket:
            self.console.print("[yellow]ID tiket tidak boleh kosong.[/yellow]")
            return

        konfirmasi = self.console.input(
            "[bold red]Hapus tiket ini secara permanen? (y/n): [/bold red]"
        ).strip().lower()

        if konfirmasi != "y":
            self.console.print("[yellow]Penghapusan dibatalkan.[/yellow]")
            return

        try:
            berhasil = self.service.hapus_tiket(int(id_tiket))

            if berhasil:
                self.console.print(
                    Panel(
                        f"[bold green]Tiket dengan ID {id_tiket} berhasil dihapus.[/bold green]",
                        title="HAPUS TIKET BERHASIL",
                        border_style="green",
                        expand=False
                    )
                )
            else:
                self.console.print("[yellow]Tiket tidak ditemukan.[/yellow]")

        except (ParkirError, ValueError, TypeError) as error:
            self.console.print(f"[bold red]Gagal menghapus tiket: {error}[/bold red]")

        except Exception as error:
            self.console.print(
                f"[bold red]Terjadi kesalahan aplikasi/database: {error}[/bold red]"
            )

    # ==========================================
    # HAPUS DATA KENDARAAN
    # ==========================================

    def hapus_data_kendaraan(self):

        tabel = Table(
            title="[bold bright_cyan]DAFTAR DATA KENDARAAN[/bold bright_cyan]",
            box=box.ROUNDED,
            border_style="bright_cyan",
            header_style="bold white",
            expand=True
        )

        tabel.add_column("PLAT NOMOR", style="bold white", justify="center")
        tabel.add_column("JENIS KENDARAAN", justify="center")
        tabel.add_column("TARIF/JAM", justify="right", style="bright_yellow")

        try:
            daftar = self.service.ambil_semua_kendaraan()

            if not daftar:
                tabel.add_row("-", "Belum ada data kendaraan", "-")
            else:
                for kendaraan in daftar:
                    tabel.add_row(
                        str(kendaraan["plat_nomor"]),
                        str(kendaraan["jenis_kendaraan"]),
                        f"Rp {kendaraan['tarif_per_jam']:,}"
                    )

            self.console.print(tabel)

            plat = self.console.input(
                "\n[bold yellow]Masukkan plat nomor kendaraan yang akan dihapus: [/bold yellow]"
            ).strip().upper()

            if not plat:
                self.console.print("[yellow]Plat nomor tidak boleh kosong.[/yellow]")
                return

            konfirmasi = self.console.input(
                "[bold red]Hapus data kendaraan ini? (y/n): [/bold red]"
            ).strip().lower()

            if konfirmasi != "y":
                self.console.print("[yellow]Penghapusan dibatalkan.[/yellow]")
                return

            berhasil = self.service.hapus_kendaraan(plat)

            if berhasil:
                self.console.print(
                    f"[bold green]Data kendaraan {plat} berhasil dihapus.[/bold green]"
                )
            else:
                self.console.print(
                    f"[yellow]Data kendaraan {plat} tidak ditemukan.[/yellow]"
                )

        except (ParkirError, ValueError, TypeError) as error:
            self.console.print(f"[bold red]Gagal menghapus kendaraan: {error}[/bold red]")

        except Exception as error:
            self.console.print(
                f"[bold red]Terjadi kesalahan aplikasi/database: {error}[/bold red]"
            )

    # ==========================================
    # HAPUS SLOT PARKIR
    # ==========================================

    def hapus_data_slot(self):

        tabel = Table(
            title="[bold bright_cyan]DAFTAR SLOT PARKIR[/bold bright_cyan]",
            box=box.ROUNDED,
            border_style="bright_cyan",
            header_style="bold white",
            expand=True
        )

        tabel.add_column("NOMOR SLOT", style="bright_cyan", justify="center")
        tabel.add_column("JENIS SLOT", justify="center")
        tabel.add_column("STATUS", justify="center")

        try:
            daftar = self.service.ambil_semua_slot()

            if not daftar:
                tabel.add_row("-", "Belum ada data slot", "-")
            else:
                for slot in daftar:
                    status = str(slot["status"])
                    warna = "green" if status == "KOSONG" else "red"

                    tabel.add_row(
                        str(slot["nomor_slot"]),
                        str(slot["jenis_slot"]),
                        f"[{warna}]{status}[/{warna}]"
                    )

            self.console.print(tabel)

            nomor_slot = self.console.input(
                "\n[bold yellow]Masukkan nomor slot yang akan dihapus: [/bold yellow]"
            ).strip().upper()

            if not nomor_slot:
                self.console.print("[yellow]Nomor slot tidak boleh kosong.[/yellow]")
                return

            konfirmasi = self.console.input(
                "[bold red]Hapus slot ini secara permanen? (y/n): [/bold red]"
            ).strip().lower()

            if konfirmasi != "y":
                self.console.print("[yellow]Penghapusan dibatalkan.[/yellow]")
                return

            berhasil = self.service.hapus_slot(nomor_slot)

            if berhasil:
                self.console.print(
                    f"[bold green]Slot {nomor_slot} berhasil dihapus.[/bold green]"
                )
            else:
                self.console.print(
                    f"[yellow]Slot {nomor_slot} tidak ditemukan.[/yellow]"
                )

        except (ParkirError, ValueError, TypeError) as error:
            self.console.print(f"[bold red]Gagal menghapus slot: {error}[/bold red]")

        except Exception as error:
            self.console.print(
                f"[bold red]Terjadi kesalahan aplikasi/database: {error}[/bold red]"
            )

    # ==========================================
    # STATISTIK PARKIR
    # ==========================================

    def hitung_statistik(self):

        total_slot = 0
        slot_kosong = 0

        for lantai in self.gedung.daftar_lantai:

            for slot in lantai.daftar_slot:

                total_slot += 1

                if slot.tersedia():
                    slot_kosong += 1

        slot_terisi = total_slot - slot_kosong

        try:

            total_tiket = len(
                self.service.ambil_semua_tiket()
            )

        except Exception:

            total_tiket = 0

        return (
            total_slot,
            slot_terisi,
            slot_kosong,
            total_tiket
        )

    def tampilkan_statistik(self):

        (
            total_slot,
            slot_terisi,
            slot_kosong,
            total_tiket
        ) = self.hitung_statistik()

        kartu_statistik = [

            Panel(
                Align.center(
                    Text(
                        f"{total_slot}\nTOTAL SLOT",
                        justify="center",
                        style="bold white"
                    )
                ),
                border_style="bright_cyan",
                box=box.ROUNDED,
                height=5,
                expand=True
            ),

            Panel(
                Align.center(
                    Text(
                        f"{slot_terisi}\nSLOT TERISI",
                        justify="center",
                        style="bold red"
                    )
                ),
                border_style="red",
                box=box.ROUNDED,
                height=5,
                expand=True
            ),

            Panel(
                Align.center(
                    Text(
                        f"{slot_kosong}\nSLOT KOSONG",
                        justify="center",
                        style="bold green"
                    )
                ),
                border_style="green",
                box=box.ROUNDED,
                height=5,
                expand=True
            ),

            Panel(
                Align.center(
                    Text(
                        f"{total_tiket}\nTOTAL TIKET",
                        justify="center",
                        style="bold bright_yellow"
                    )
                ),
                border_style="yellow",
                box=box.ROUNDED,
                height=5,
                expand=True
            )
        ]

        self.console.print(
            "\n[bold bright_cyan]RINGKASAN PARKIR[/bold bright_cyan]"
        )

        self.console.print(
            Columns(
                kartu_statistik,
                equal=True,
                expand=True,
                padding=(0, 1)
            )
        )

    # ==========================================
    # MENU UTAMA
    # ==========================================

    def tampilkan_menu(self):

        menu = Table(
            title="[bold bright_cyan]MENU UTAMA[/bold bright_cyan]",
            box=box.DOUBLE,
            border_style="bright_cyan",
            header_style="bold white",
            expand=True
        )

        menu.add_column(
            "PILIHAN",
            justify="center",
            style="bold bright_yellow"
        )

        menu.add_column(
            "FITUR",
            style="white"
        )

        menu.add_row("1", "Parkir Kendaraan")
        menu.add_row("2", "Lihat Tiket Parkir")
        menu.add_row("3", "Kendaraan Keluar")
        menu.add_row("4", "Statistik Parkir")
        menu.add_row("5", "Hapus Tiket Parkir")
        menu.add_row("6", "Hapus Data Kendaraan")
        menu.add_row("7", "Hapus Slot Parkir")
        menu.add_row("0", "Keluar Program")

        self.console.print(menu)

    # ==========================================
    # PERINGATAN DATA TIKET BERMASALAH
    # ==========================================

    def tampilkan_peringatan_tiket(self):
        """
        Menampilkan peringatan jika ditemukan tiket aktif
        yang jenis kendaraannya tidak sesuai dengan slot.
        """

        daftar_masalah = self.service.tiket_bermasalah

        if not daftar_masalah:
            return

        isi = (
            "[bold yellow]Ditemukan tiket aktif dengan data yang "
            "tidak sesuai.[/bold yellow]\n"
            "Parkir kendaraan baru sementara dinonaktifkan untuk "
            "mencegah penggunaan slot yang bermasalah.\n\n"
        )

        for masalah in daftar_masalah:
            isi += (
                f"ID Tiket       : {masalah['id_tiket']}\n"
                f"Plat Nomor     : {masalah['plat_nomor']}\n"
                f"Jenis Kendaraan: {masalah['jenis_kendaraan']}\n"
                f"Nomor Slot     : {masalah['nomor_slot']}\n"
                f"Jenis Slot     : {masalah['jenis_slot']}\n\n"
            )

        isi += (
            "[dim]Perbaiki data tiket di database, kemudian "
            "jalankan ulang aplikasi.[/dim]"
        )

        self.console.print(
            Panel(
                isi,
                title="[bold yellow]PERINGATAN DATA PARKIR[/bold yellow]",
                border_style="yellow",
                box=box.ROUNDED,
                padding=(1, 2),
                expand=True
            )
        )

    # ==========================================
    # LOOP MENU
    # ==========================================

    def menu_utama(self):

        while True:

            self.console.clear()

            self.tampilkan_header()
            self.tampilkan_peringatan_tiket()
            self.tampilkan_area_parkir()
            self.tampilkan_menu()

            pilihan = self.console.input(
                "\n[bold yellow]Pilih menu: [/bold yellow]"
            ).strip()

            self.console.clear()

            if pilihan == "1":

                self.parkir_kendaraan()

            elif pilihan == "2":

                self.tampilkan_tiket()

            elif pilihan == "3":

                self.kendaraan_keluar()

            elif pilihan == "4":

                self.tampilkan_statistik()

            elif pilihan == "5":

                self.hapus_tiket()

            elif pilihan == "6":

                self.hapus_data_kendaraan()

            elif pilihan == "7":

                self.hapus_data_slot()

            elif pilihan == "0":

                self.console.print(
                    Panel(
                        "[bold green]Terima kasih telah menggunakan "
                        "Gedung Parkir Otomatis![/bold green]",
                        title="PROGRAM SELESAI",
                        border_style="green",
                        box=box.DOUBLE,
                        expand=False
                    )
                )

                break

            else:

                self.console.print(
                    "[bold red]Pilihan menu tidak valid![/bold red]"
                )

            self.console.input(
                "\n[dim]Tekan ENTER untuk kembali ke menu...[/dim]"
            )


# ==========================================
# MENJALANKAN APLIKASI
# ==========================================

if __name__ == "__main__":

    try:

        aplikasi = AplikasiParkir()
        aplikasi.menu_utama()

    except Exception as error:

        console.print(
            f"\n[bold red]Aplikasi gagal dijalankan: {error}[/bold red]"
        )