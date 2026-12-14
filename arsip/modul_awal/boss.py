import random
import pygame

DAFTAR_SKILL = ["rintangan", "blindness", "minigame"]


class Boss:
    def __init__(self, hp_maks=50, interval_skill=10):
        self.hp_maks = hp_maks
        self.interval_skill = interval_skill      # skill keluar tiap HP turun sebanyak ini
        self.font = pygame.font.SysFont("arial", 22)
        self.reset()

    def reset(self):
        self.hp = self.hp_maks
        self.batas_skill = self.hp_maks - self.interval_skill     # skill pertama di HP 40

    def serang(self, jumlah_garis):
        # kurangi HP. Hasilnya: nama skill yang keluar, atau None kalau tidak ada
        self.hp = max(0, self.hp - jumlah_garis)

        skill = None
        if self.hp > 0 and self.hp <= self.batas_skill:
            skill = random.choice(DAFTAR_SKILL)
            while self.batas_skill >= self.hp:                   # pindah ke batas berikutnya
                self.batas_skill -= self.interval_skill
        return skill

    def kalah(self):
        return self.hp <= 0

    def gambar(self, layar, x, y, lebar, tinggi):
        pygame.draw.rect(layar, (80, 60, 70), (x, y, lebar, tinggi), border_radius=6)
        isi = int(lebar * self.hp / self.hp_maks)
        if isi > 0:
            pygame.draw.rect(layar, (220, 50, 80), (x, y, isi, tinggi), border_radius=6)
        teks = self.font.render("BOSS  " + str(self.hp) + "/" + str(self.hp_maks), True, (255, 255, 255))
        layar.blit(teks, (x + lebar // 2 - teks.get_width() // 2,
                          y + tinggi // 2 - teks.get_height() // 2))
