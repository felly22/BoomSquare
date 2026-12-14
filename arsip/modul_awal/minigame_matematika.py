import random
import pygame


class MiniGameMatematika:
    def __init__(self, lebar, tinggi, durasi=45, target=5, tingkat=1):
        self.lebar = lebar
        self.tinggi = tinggi
        self.durasi = durasi              # detik
        self.target = target              # jumlah jawaban benar yang dibutuhkan
        self.tingkat = tingkat            # 1 mudah, 2 sedang, 3 sulit
        self.font = pygame.font.SysFont("arial", 28)
        self.font_besar = pygame.font.SysFont("arial", 64)
        self.mulai = pygame.time.get_ticks()
        self.benar = 0
        self.ketikan = ""
        self.info = ""
        self.selesai = False
        self.berhasil = False
        self.buat_soal()

    def sisa_waktu(self):
        berlalu = (pygame.time.get_ticks() - self.mulai) / 1000
        return max(0, self.durasi - berlalu)

    def buat_soal(self):
        if self.tingkat == 1:
            daftar_op = ["+", "-"]
            maks = 10
        elif self.tingkat == 2:
            daftar_op = ["+", "-", "x"]
            maks = 20
        else:
            daftar_op = ["+", "-", "x"]
            maks = 50

        self.op = random.choice(daftar_op)
        if self.op == "x":
            self.a = random.randint(2, 5 + 3 * self.tingkat)
            self.b = random.randint(2, 9)
        else:
            self.a = random.randint(1, maks)
            self.b = random.randint(1, maks)
            if self.op == "-" and self.b > self.a:        # hindari hasil negatif
                self.a, self.b = self.b, self.a

        if self.op == "+":
            self.jawaban = self.a + self.b
        elif self.op == "-":
            self.jawaban = self.a - self.b
        else:
            self.jawaban = self.a * self.b
        self.ketikan = ""

    def handle_event(self, event):
        if self.selesai:
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.ketikan = self.ketikan[:-1]
            elif event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
                self.periksa()
            elif event.unicode.isdigit() and len(self.ketikan) < 4:
                self.ketikan += event.unicode

    def periksa(self):
        if self.ketikan == "":
            return
        if int(self.ketikan) == self.jawaban:
            self.benar += 1
            self.info = "Benar!"
            if self.benar >= self.target:
                self.selesai = True
                self.berhasil = True
                return
        else:
            self.info = "Salah! Jawabannya " + str(self.jawaban)
        self.buat_soal()

    def update(self):
        if not self.selesai and self.sisa_waktu() <= 0:
            self.selesai = True
            self.berhasil = False

    def gambar(self, layar):
        layar.fill((45, 30, 70))
        tengah = self.lebar // 2

        judul = self.font.render("MINI GAME: MATEMATIKA", True, (255, 255, 255))
        layar.blit(judul, (tengah - judul.get_width() // 2, 40))

        # bar waktu
        sisa = self.sisa_waktu()
        panjang = self.lebar - 80
        pygame.draw.rect(layar, (90, 70, 110), (40, 100, panjang, 20), border_radius=8)
        isi = int(panjang * sisa / self.durasi)
        if isi > 0:
            if sisa > 10:
                warna = (80, 200, 120)
            else:
                warna = (230, 70, 70)
            pygame.draw.rect(layar, warna, (40, 100, isi, 20), border_radius=8)

        t_waktu = self.font.render("Sisa waktu: " + str(int(sisa)) + " detik", True, (230, 220, 240))
        layar.blit(t_waktu, (tengah - t_waktu.get_width() // 2, 135))

        t_benar = self.font.render("Benar: " + str(self.benar) + " / " + str(self.target), True, (255, 200, 120))
        layar.blit(t_benar, (tengah - t_benar.get_width() // 2, 180))

        # soal
        soal = str(self.a) + " " + self.op + " " + str(self.b) + " = ?"
        t_soal = self.font_besar.render(soal, True, (255, 255, 255))
        layar.blit(t_soal, (tengah - t_soal.get_width() // 2, 260))

        # kotak jawaban
        kotak = pygame.Rect(tengah - 110, 360, 220, 70)
        pygame.draw.rect(layar, (255, 255, 255), kotak, border_radius=10)
        t_ketik = self.font_besar.render(self.ketikan, True, (45, 30, 70))
        layar.blit(t_ketik, (kotak.centerx - t_ketik.get_width() // 2,
                             kotak.centery - t_ketik.get_height() // 2))

        t_info = self.font.render(self.info, True, (255, 220, 120))
        layar.blit(t_info, (tengah - t_info.get_width() // 2, 455))

        t_petunjuk = self.font.render("Ketik jawaban, lalu tekan Enter", True, (190, 170, 210))
        layar.blit(t_petunjuk, (tengah - t_petunjuk.get_width() // 2, 540))
