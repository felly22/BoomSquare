import random
import pygame

KOSONG = 0
ISI = 1
RINTANGAN = 2


class Board:
    def __init__(self, jumlah=8, ukuran_kotak=60, rintangan_awal=None, jumlah_permata=0):
        self.jumlah = jumlah
        self.ukuran_kotak = ukuran_kotak
        if rintangan_awal is None:
            rintangan_awal = []
        self.rintangan_awal = rintangan_awal
        self.jumlah_permata = jumlah_permata      # berapa permata yang ada di papan
        self.reset()

    def reset(self):
        self.grid = [[KOSONG] * self.jumlah for _ in range(self.jumlah)]
        self.permata = set()                      # kumpulan posisi (baris, kolom) permata
        self.permata_terkumpul = 0
        self.tambah_rintangan(self.rintangan_awal)
        self.tambah_permata_acak(self.jumlah_permata)

    # ---------- rintangan ----------
    def tambah_rintangan(self, daftar_posisi):
        for r, c in daftar_posisi:
            if self.grid[r][c] == KOSONG:
                self.grid[r][c] = RINTANGAN

    def tambah_rintangan_acak(self, jumlah_rintangan):
        kosong = []
        for r in range(self.jumlah):
            for c in range(self.jumlah):
                if self.grid[r][c] == KOSONG:
                    kosong.append((r, c))
        random.shuffle(kosong)
        self.tambah_rintangan(kosong[:jumlah_rintangan])

    def jumlah_rintangan(self):
        total = 0
        for baris in self.grid:
            for kotak in baris:
                if kotak == RINTANGAN:
                    total += 1
        return total

    # ---------- permata ----------
    def tambah_permata(self, daftar_posisi):
        for posisi in daftar_posisi:
            self.permata.add(posisi)

    def tambah_permata_acak(self, jumlah_permata):
        # pilih kotak kosong yang belum ada permatanya
        kosong = []
        for r in range(self.jumlah):
            for c in range(self.jumlah):
                if self.grid[r][c] == KOSONG and (r, c) not in self.permata:
                    kosong.append((r, c))
        random.shuffle(kosong)
        for posisi in kosong[:jumlah_permata]:
            self.permata.add(posisi)

    # ---------- papan ----------
    def kotak_dari_posisi(self, mx, my):
        return my // self.ukuran_kotak, mx // self.ukuran_kotak

    def bisa_ditaruh(self, block, r, c):
        for dr, dc in block.bentuk:
            rr = r + dr
            cc = c + dc
            if rr < 0 or rr >= self.jumlah or cc < 0 or cc >= self.jumlah:
                return False
            if self.grid[rr][cc] != KOSONG:
                return False
        return True

    def taruh(self, block, r, c):
        for dr, dc in block.bentuk:
            self.grid[r + dr][c + dc] = ISI
        garis = self.hapus_garis()
        if block.bom:
            self.ledakan(r, c)
        return garis

    def ledakan(self, r, c):
        hancur = 0
        for rr in range(r - 1, r + 2):
            for cc in range(c - 1, c + 2):
                if 0 <= rr < self.jumlah and 0 <= cc < self.jumlah:
                    if self.grid[rr][cc] != KOSONG:
                        hancur += 1
                        self.grid[rr][cc] = KOSONG
        return hancur

    def hapus_garis(self):
        baris_penuh = []
        for r in range(self.jumlah):
            if KOSONG not in self.grid[r]:
                baris_penuh.append(r)

        kolom_penuh = []
        for c in range(self.jumlah):
            penuh = True
            for r in range(self.jumlah):
                if self.grid[r][c] == KOSONG:
                    penuh = False
            if penuh:
                kolom_penuh.append(c)

        # kumpulkan permata yang ada di garis yang penuh
        terkumpul = 0
        for (r, c) in list(self.permata):
            if r in baris_penuh or c in kolom_penuh:
                self.permata.remove((r, c))
                terkumpul += 1
        self.permata_terkumpul += terkumpul

        for r in baris_penuh:
            for c in range(self.jumlah):
                self.grid[r][c] = KOSONG
        for c in kolom_penuh:
            for r in range(self.jumlah):
                self.grid[r][c] = KOSONG

        if terkumpul > 0:
            self.tambah_permata_acak(terkumpul)      # permata baru muncul

        return len(baris_penuh) + len(kolom_penuh)

    def ada_langkah(self, daftar_balok):
        for block in daftar_balok:
            if block is not None:
                for r in range(self.jumlah):
                    for c in range(self.jumlah):
                        if self.bisa_ditaruh(block, r, c):
                            return True
        return False

    # ---------- menggambar ----------
    def gambar(self, layar, warna_kosong, warna_isi,
               warna_rintangan=(110, 90, 100), warna_permata=(60, 190, 255)):
        for r in range(self.jumlah):
            for c in range(self.jumlah):
                x = c * self.ukuran_kotak
                y = r * self.ukuran_kotak
                nilai = self.grid[r][c]
                if nilai == ISI:
                    warna = warna_isi
                elif nilai == RINTANGAN:
                    warna = warna_rintangan
                else:
                    warna = warna_kosong
                kotak = (x + 2, y + 2, self.ukuran_kotak - 4, self.ukuran_kotak - 4)
                pygame.draw.rect(layar, warna, kotak)
                if nilai == RINTANGAN:
                    pygame.draw.line(layar, (60, 45, 55), (x + 14, y + 14),
                                     (x + self.ukuran_kotak - 14, y + self.ukuran_kotak - 14), 4)
                    pygame.draw.line(layar, (60, 45, 55), (x + self.ukuran_kotak - 14, y + 14),
                                     (x + 14, y + self.ukuran_kotak - 14), 4)

        # permata digambar terakhir supaya tetap terlihat di atas balok
        for (r, c) in self.permata:
            cx = c * self.ukuran_kotak + self.ukuran_kotak // 2
            cy = r * self.ukuran_kotak + self.ukuran_kotak // 2
            titik = [(cx, cy - 16), (cx + 14, cy), (cx, cy + 16), (cx - 14, cy)]
            pygame.draw.polygon(layar, warna_permata, titik)
            pygame.draw.polygon(layar, (255, 255, 255), titik, 2)

    def gambar_bayangan(self, layar, block, r, c):
        if self.bisa_ditaruh(block, r, c):
            warna = (255, 160, 190)
        else:
            warna = (200, 80, 80)
        for dr, dc in block.bentuk:
            rr = r + dr
            cc = c + dc
            if 0 <= rr < self.jumlah and 0 <= cc < self.jumlah:
                px = cc * self.ukuran_kotak + 2
                py = rr * self.ukuran_kotak + 2
                pygame.draw.rect(layar, warna, (px, py, self.ukuran_kotak - 4, self.ukuran_kotak - 4))

        if block.bom and 0 <= r < self.jumlah and 0 <= c < self.jumlah:
            kiri = max(c - 1, 0)
            kanan = min(c + 1, self.jumlah - 1)
            atas = max(r - 1, 0)
            bawah = min(r + 1, self.jumlah - 1)
            lebar = (kanan - kiri + 1) * self.ukuran_kotak
            tinggi = (bawah - atas + 1) * self.ukuran_kotak
            pygame.draw.rect(layar, (255, 170, 0),
                             (kiri * self.ukuran_kotak, atas * self.ukuran_kotak, lebar, tinggi), 3)
