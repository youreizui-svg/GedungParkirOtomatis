
import time

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.live import Live
from rich.align import Align
from rich.text import Text
from rich import box

from gedung_parkir import (
    Motor,
    Mobil,
    MobilListrik,
    GedungParkir
)

from exception import (
    ParkirError,
    ParkirPenuhError
)


console = Console()


# ==================================================
# INISIALISASI GEDUNG PARKIR
# ==================================================

gedung = GedungParkir("Gedung Parkir Otomatis")
gedung.tambah_lantai(2)


# ==================================================
# HEADER
# ==================================================

def tampilkan_header():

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

    console.print(
        Panel(
            Align.center(isi),
            border_style="cyan",
            box=box.DOUBLE,
            padding=(1, 2),
            expand=True
        )
    )


# ==================================================
# MENCARI TIKET AKTIF BERDASARKAN SLOT
# ==================================================

def cari_tiket_slot(slot):

    for tiket in gedung.daftar_tiket:

        if (
            tiket.slot is slot
            and tiket.waktu_keluar is None
        ):
            return tiket

    return None


# ==================================================
# DENAH AREA PARKIR
# ==================================================

def tampilkan_area_parkir():

    console.print(
        "\n[bold cyan]DENAH AREA PARKIR[/bold cyan]"
    )

    for lantai in gedung.daftar_lantai:

        console.print(
            f"\n[bold yellow]LANTAI {lantai.nomor_lantai}[/bold yellow]"
        )

        # Satu tabel memenuhi lebar terminal
        area = Table.grid(
            expand=True,
            padding=(0, 1)
        )

        # Tiga kolom dengan lebar seimbang
        for _ in range(3):
            area.add_column(
                ratio=1,
                justify="center"
            )

        daftar_petak = []

        for slot in lantai.daftar_slot:

            tiket = cari_tiket_slot(slot)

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

            # Setiap petak memiliki panel sendiri
            petak = Panel(
                Align.center(isi),
                title=f"[bold white]{slot.nomor_slot}[/bold white]",
                border_style=warna,
                box=box.SQUARE,
                height=10,
                padding=(1, 1),
                expand=True
            )

            daftar_petak.append(petak)

        # Susun petak dalam baris berisi tiga kolom
        for i in range(0, len(daftar_petak), 3):

            baris = daftar_petak[i:i + 3]

            while len(baris) < 3:
                baris.append("")

            area.add_row(*baris)

        console.print(area)


# ==================================================
# ANIMASI KENDARAAN
# ==================================================

def animasikan_kendaraan(ikon, slot, arah="masuk"):

    nomor_lantai = None

    for lantai in gedung.daftar_lantai:

        if slot in lantai.daftar_slot:
            nomor_lantai = lantai.nomor_lantai
            break

    # Lebar animasi mengikuti lebar terminal
    lebar_panel = console.size.width
    lebar_jalan = max(30, lebar_panel - 4)

    posisi_tengah = lebar_jalan // 2

    if arah == "masuk":

        judul = f"LANTAI {nomor_lantai}"
        pesan = f"KENDARAAN MENUJU PETAK {slot.nomor_slot}"

        # Mulai dari pojok kanan menuju tengah
        posisi = range(
            lebar_jalan - 2,
            posisi_tengah,
            -1
        )

    else:

        judul = f"LANTAI {nomor_lantai}"
        pesan = f"KENDARAAN KELUAR DARI PETAK {slot.nomor_slot}"

        # Mulai dari tengah menuju pojok kiri
        posisi = range(
            posisi_tengah,
            -2,
            -1
        )

    with Live(
        console=console,
        refresh_per_second=30
    ) as live:

        for i in posisi:

            jalan = Text()

            # Posisi kendaraan
            jalan.append(" " * max(0, i))
            jalan.append(ikon, style="bold")

            sisa = max(
                0,
                lebar_jalan - max(0, i) - 2
            )

            jalan.append(" " * sisa)

            # Garis jalan
            jalan.append("\n")
            jalan.append(
                "━" * lebar_jalan,
                style="dim"
            )

            tampilan = Panel(
                jalan,
                title=judul,
                subtitle=pesan,
                border_style="cyan",
                width=lebar_panel,
                padding=(1, 1),
                expand=False
            )

            live.update(tampilan)

            time.sleep(0.06)

        if arah == "keluar":

            # Kendaraan menghilang setelah keluar layar
            tampilan_akhir = Panel(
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

            live.update(tampilan_akhir)
            time.sleep(0.3)

    if arah == "masuk":

        console.print(
            f"[green]Kendaraan berhenti di tengah menuju petak {slot.nomor_slot}.[/green]"
        )

    else:

        console.print(
            "[green]Kendaraan berhasil meninggalkan area parkir.[/green]"
        )


# ==================================================
# MEMBUAT OBJEK KENDARAAN
# ==================================================

def buat_kendaraan(pilihan, plat):

    pilihan = pilihan.strip().lower()

    if pilihan in ("1", "motor"):

        return Motor(plat), "🏍️"

    elif pilihan in ("2", "mobil"):

        return Mobil(plat), "🚗"

    elif pilihan in ("3", "mobil listrik", "mobillistrik"):

        return MobilListrik(plat), "🚙"

    else:

        raise ValueError(
            "Pilihan jenis kendaraan tidak valid."
        )


# ==================================================
# PARKIR KENDARAAN
# ==================================================

def parkir_kendaraan():

    console.print(
        "\n[bold cyan]PARKIR KENDARAAN[/bold cyan]"
    )

    console.print("1. Motor")
    console.print("2. Mobil")
    console.print("3. Mobil Listrik")

    pilihan = console.input(
        "\nPilih jenis kendaraan: "
    )

    plat = console.input(
        "Masukkan plat nomor: "
    ).strip()

    try:

        kendaraan, ikon = buat_kendaraan(
            pilihan,
            plat
        )

        waktu_masuk = int(
            console.input(
                "Masukkan waktu masuk (jam): "
            )
        )

        tiket = gedung.parkir(
            kendaraan,
            waktu_masuk
        )

        if tiket is None:

            raise ParkirPenuhError(
                "Tidak ada slot parkir yang tersedia",
                plat_nomor=plat
            )

        # Animasi kendaraan masuk
        animasikan_kendaraan(
            ikon,
            tiket.slot,
            "masuk"
        )

        # Panel mengikuti ukuran isi informasi
        console.print(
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

        tampilkan_area_parkir()

    except ParkirError as error:

        console.print(
            f"\n[bold red]Gagal: {error}[/bold red]"
        )

    except ValueError as error:

        console.print(
            f"\n[bold red]Gagal: {error}[/bold red]"
        )


# ==================================================
# MENAMPILKAN DAFTAR TIKET
# ==================================================

def tampilkan_tiket():

    tabel = Table(
        title="DAFTAR TIKET PARKIR",
        box=box.ROUNDED,
        expand=True
    )

    tabel.add_column(
        "ID TIKET",
        justify="center"
    )

    tabel.add_column(
        "PLAT NOMOR",
        justify="center"
    )

    tabel.add_column(
        "SLOT",
        justify="center"
    )

    tabel.add_column(
        "STATUS",
        justify="center"
    )

    for tiket in gedung.daftar_tiket:

        if tiket.waktu_keluar is None:

            status = "[green]AKTIF[/green]"

        else:

            status = "[red]SELESAI[/red]"

        tabel.add_row(
            str(tiket.id_tiket),
            tiket.kendaraan.plat_nomor,
            tiket.slot.nomor_slot,
            status
        )

    console.print(tabel)


# ==================================================
# KENDARAAN KELUAR
# ==================================================

def kendaraan_keluar():

    console.print(
        "\n[bold cyan]KENDARAAN KELUAR[/bold cyan]"
    )

    id_tiket = console.input(
        "Masukkan ID tiket: "
    ).strip()

    tiket = next(
        (
            t for t in gedung.daftar_tiket
            if str(t.id_tiket) == id_tiket
            and t.waktu_keluar is None
        ),
        None
    )

    if tiket is None:

        console.print(
            "[red]Tiket tidak ditemukan atau sudah digunakan![/red]"
        )

        return

    try:

        waktu_keluar = int(
            console.input(
                "Masukkan waktu keluar (jam): "
            )
        )

        if isinstance(tiket.kendaraan, MobilListrik):

            ikon = "🚙"

        elif isinstance(tiket.kendaraan, Motor):

            ikon = "🏍️"

        else:

            ikon = "🚗"

        # Animasi kendaraan keluar
        animasikan_kendaraan(
            ikon,
            tiket.slot,
            "keluar"
        )

        biaya = gedung.keluar(
            tiket.id_tiket,
            waktu_keluar
        )

        console.print(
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

        tampilkan_area_parkir()

    except (ParkirError, ValueError) as error:

        console.print(
            f"[red]Gagal: {error}[/red]"
        )


# ==================================================
# STATISTIK GEDUNG PARKIR
# ==================================================

def tampilkan_statistik():

    total_slot = 0
    slot_kosong = 0

    for lantai in gedung.daftar_lantai:

        for slot in lantai.daftar_slot:

            total_slot += 1

            if slot.tersedia():

                slot_kosong += 1

    slot_terisi = total_slot - slot_kosong

    tabel = Table(
        title="STATISTIK GEDUNG PARKIR OTOMATIS",
        box=box.ROUNDED,
        expand=True
    )

    tabel.add_column("KETERANGAN")

    tabel.add_column(
        "JUMLAH",
        justify="center"
    )

    tabel.add_row(
        "Total Slot",
        str(total_slot)
    )

    tabel.add_row(
        "Slot Terisi",
        str(slot_terisi)
    )

    tabel.add_row(
        "Slot Kosong",
        str(slot_kosong)
    )

    tabel.add_row(
        "Total Tiket",
        str(len(gedung.daftar_tiket))
    )

    console.print(tabel)


# ==================================================
# MENU UTAMA
# ==================================================

def menu_utama():

    while True:

        console.clear()

        tampilkan_header()

        tampilkan_statistik()

        tampilkan_area_parkir()

        menu = Table(
            title="MENU UTAMA",
            box=box.DOUBLE,
            expand=True
        )

        menu.add_column(
            "PILIHAN",
            justify="center"
        )

        menu.add_column("FITUR")

        menu.add_row(
            "1",
            "Parkir Kendaraan"
        )

        menu.add_row(
            "2",
            "Lihat Tiket Parkir"
        )

        menu.add_row(
            "3",
            "Kendaraan Keluar"
        )

        menu.add_row(
            "4",
            "Statistik Parkir"
        )

        menu.add_row(
            "0",
            "Keluar Program"
        )

        console.print(menu)

        pilihan = console.input(
            "\n[bold yellow]Pilih menu: [/bold yellow]"
        )

        console.clear()

        if pilihan == "1":

            parkir_kendaraan()

        elif pilihan == "2":

            tampilkan_tiket()

        elif pilihan == "3":

            kendaraan_keluar()

        elif pilihan == "4":

            tampilkan_statistik()

        elif pilihan == "0":

            console.print(
                Panel(
                    "[bold green]Terima kasih telah menggunakan "
                    "Gedung Parkir Otomatis![/bold green]",
                    border_style="green",
                    expand=False
                )
            )

            break

        else:

            console.print(
                "[red]Pilihan menu tidak valid![/red]"
            )

        console.input(
            "\nTekan ENTER untuk kembali ke menu..."
        )


# ==================================================
# PROGRAM UTAMA
# ==================================================

if __name__ == "__main__":

    menu_utama()
