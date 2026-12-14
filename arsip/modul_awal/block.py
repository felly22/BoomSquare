import pygame
import random

BENTUK = [
    [(0, 0)],
    [(0, 0), (0, 1)],
    [(0, 0), (0, 1), (0, 2)],
    [(0, 0), (0, 1), (1, 0), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (2, 1)],
    [(0, 0), (0, 1), (0, 2), (1, 1)],
]

PELUANG_BOM = 0.1       # 0.1 = 10% balok yang muncul adalah bom


class Block:
    def __init__(self, bentuk=None, bom=None):
        if bom is None:                          # tidak ditentukan: tentukan secara acak
            if bentuk is None:
                bom = random.random() < PELUANG_BOM
            else:
                bom = False
        self.bom = bom

        if bom:
            bentuk = [(0, 0)]                    # bom selalu 1 kotak
        elif bentuk is None:
            bentuk = random.choice(BENTUK)
        self.bentuk = bentuk

    def jumlah_kotak(self):
        return len(self.bentuk)

    def gambar(self, layar, x0, y0, ukuran, warna):
        if self.bom:
            pygame.draw.rect(layar, (50, 40, 50), (x0 + 1, y0 + 1, ukuran - 2, ukuran - 2))
            pygame.draw.circle(layar, (255, 170, 0), (x0 + ukuran // 2, y0 + ukuran // 2), ukuran // 4)
            return
        for dr, dc in self.bentuk:
            x = x0 + dc * ukuran
            y = y0 + dr * ukuran
            pygame.draw.rect(layar, warna, (x + 1, y + 1, ukuran - 2, ukuran - 2))
