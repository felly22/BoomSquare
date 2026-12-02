import pygame


class Board:
    def __init__(self, jumlah=8, ukuran_kotak=60):
        self.jumlah = jumlah
        self.ukuran_kotak = ukuran_kotak
        self.grid = [[0] * jumlah for _ in range(jumlah)]

    def reset(self):
        self.grid = [[0] * self.jumlah for _ in range(self.jumlah)]

    def kotak_dari_posisi(self, mx, my):
        # ubah posisi mouse (piksel) jadi nomor baris dan kolom
        return my // self.ukuran_kotak, mx // self.ukuran_kotak

    def bisa_ditaruh(self, block, r, c):
        for dr, dc in block.bentuk:
            rr = r + dr
            cc = c + dc
            if rr < 0 or rr >= self.jumlah or cc < 0 or cc >= self.jumlah:
                return False
            if self.grid[rr][cc] != 0:
                return False
        return True

    def taruh(self, block, r, c):
        # pasang balok, lalu hapus garis penuh. Hasil: jumlah garis yang terhapus
        for dr, dc in block.bentuk:
            self.grid[r + dr][c + dc] = 1
        return self.hapus_garis()

    def hapus_garis(self):
        baris_penuh = []
        for r in range(self.jumlah):
            if 0 not in self.grid[r]:
                baris_penuh.append(r)

        kolom_penuh = []
        for c in range(self.jumlah):
            penuh = True
            for r in range(self.jumlah):
                if self.grid[r][c] == 0:
                    penuh = False
            if penuh:
                kolom_penuh.append(c)

        for r in baris_penuh:
            for c in range(self.jumlah):
                self.grid[r][c] = 0
        for c in kolom_penuh:
            for r in range(self.jumlah):
                self.grid[r][c] = 0

        return len(baris_penuh) + len(kolom_penuh)

    def ada_langkah(self, daftar_balok):
        # daftar_balok boleh berisi None (balok yang sudah terpakai)
        for block in daftar_balok:
            if block is not None:
                for r in range(self.jumlah):
                    for c in range(self.jumlah):
                        if self.bisa_ditaruh(block, r, c):
                            return True
        return False

    def gambar(self, layar, warna_kosong, warna_isi):
        for r in range(self.jumlah):
            for c in range(self.jumlah):
                x = c * self.ukuran_kotak
                y = r * self.ukuran_kotak
                if self.grid[r][c] == 1:
                    warna = warna_isi
                else:
                    warna = warna_kosong
                pygame.draw.rect(layar, warna,
                                 (x + 2, y + 2, self.ukuran_kotak - 4, self.ukuran_kotak - 4))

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