import pygame
import random

# bentuk balok: daftar (baris, kolom) dari pojok kiri atas balok
BENTUK = [
    [(0, 0)],
    [(0, 0), (0, 1)],
    [(0, 0), (0, 1), (0, 2)],
    [(0, 0), (0, 1), (1, 0), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (2, 1)],
    [(0, 0), (0, 1), (0, 2), (1, 1)],
]


class Block:
    def __init__(self, bentuk=None):
        if bentuk is None:                     # kalau tidak ditentukan, pilih acak
            bentuk = random.choice(BENTUK)
        self.bentuk = bentuk

    def jumlah_kotak(self):
        return len(self.bentuk)

    def gambar(self, layar, x0, y0, ukuran, warna):
        for dr, dc in self.bentuk:
            x = x0 + dc * ukuran
            y = y0 + dr * ukuran
            pygame.draw.rect(layar, warna, (x + 1, y + 1, ukuran - 2, ukuran - 2))