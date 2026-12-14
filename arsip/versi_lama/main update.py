import random
import pygame

from settings import (
    TITLE,
    FPS,
    UKURAN_KOTAK,
    JUMLAH,
    LEBAR_PAPAN,
    TINGGI_AREA_BALOK,
    TINGGI_LAYAR,
    LEBAR_SLOT,
    WARNA_BG,
    WARNA_KOSONG,
    WARNA_ISI,
    WARNA_TEKS
)

from board import Board
from block import Block
from boss import Boss
from minigame_matematika import MiniGameMatematika

pygame.init()

MODE_BOSS = True             # True = ada boss (untuk mencoba). False = game biasa

#udah ada di settings.py UKURAN_KOTAK = 60
#udah ada di settings.py JUMLAH = 8
#udah ada di settings.py LEBAR_PAPAN = UKURAN_KOTAK * JUMLAH
#udah ada di settings.py TINGGI_AREA_BALOK = 195
#udah ada di settings.py TINGGI_LAYAR = LEBAR_PAPAN + TINGGI_AREA_BALOK
#udah ada di settings.py LEBAR_SLOT = LEBAR_PAPAN // 3
#udah ada di settings.py WARNA_BG = (255, 240, 245)
#udah ada di settings.py WARNA_KOSONG = (255, 214, 224)
#udah ada di settings.py WARNA_ISI = (255, 105, 150)
#udah ada di settings.py WARNA_TEKS = (120, 40, 70)

layar = pygame.display.set_mode(
    (LEBAR_PAPAN, TINGGI_LAYAR),
    pygame.RESIZABLE
)

pygame.display.set_caption(TITLE)
font = pygame.font.SysFont("arial", 28)
font_besar = pygame.font.SysFont("arial", 56)


def buat_tiga_balok():
    return [Block() for _ in range(3)]


board = Board(JUMLAH, UKURAN_KOTAK, [(2, 3), (2, 4), (5, 1), (6, 6)], 3)
if MODE_BOSS:
    boss = Boss(50, 10)
else:
    boss = None

skor = 0
balok = buat_tiga_balok()
terpilih = 0
menyeret = False
game_over = False
menang = False
pesan = ""
pesan_sampai = 0
buta_sisa = 0
sisi_buta = "kiri"
minigame = None              # berisi object mini game saat sedang dimainkan

jalan = True
while jalan:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            jalan = False

        # selama mini game, semua kejadian dikirim ke mini game
        if minigame is not None:
            minigame.handle_event(event)
            continue

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and (game_over or menang):
                board.reset()
                if boss is not None:
                    boss.reset()
                skor = 0
                balok = buat_tiga_balok()
                terpilih = 0
                menyeret = False
                game_over = False
                menang = False
                pesan = ""
                buta_sisa = 0

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not game_over and not menang:
            mx, my = event.pos
            if my >= LEBAR_PAPAN and my < LEBAR_PAPAN + 110:
                slot = mx // LEBAR_SLOT
                if balok[slot] is not None:
                    terpilih = slot
                    menyeret = True

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and menyeret:
            menyeret = False
            mx, my = event.pos
            if my < LEBAR_PAPAN:
                baris, kolom = board.kotak_dari_posisi(mx, my)
                block_dipilih = balok[terpilih]
                if block_dipilih is not None and board.bisa_ditaruh(block_dipilih, baris, kolom):
                    garis = board.taruh(block_dipilih, baris, kolom)
                    skor += block_dipilih.jumlah_kotak()

                    if buta_sisa > 0:
                        buta_sisa -= 1

                    if garis > 0:
                        tambah = garis * 100
                        if garis >= 2:
                            tambah = int(tambah * 1.5)
                        skor += tambah

                        if boss is not None:
                            skill = boss.serang(garis)
                            if skill == "rintangan":
                                board.tambah_rintangan_acak(3)
                                pesan = "Boss: rintangan muncul!"
                            elif skill == "blindness":
                                buta_sisa = 3
                                sisi_buta = random.choice(["kiri", "kanan", "atas", "bawah"])
                                pesan = "Boss: papan tertutup 3 langkah!"
                            elif skill == "minigame":
                                tingkat = min(3, 1 + (boss.hp_maks - boss.hp) // 20)
                                minigame = MiniGameMatematika(LEBAR_PAPAN, TINGGI_LAYAR, 45, 5, tingkat)
                            if skill is not None:
                                pesan_sampai = pygame.time.get_ticks() + 2000

                            if boss.kalah():
                                menang = True

                    balok[terpilih] = None

                    if balok == [None, None, None]:
                        balok = buat_tiga_balok()
                        terpilih = 0
                    else:
                        for i in range(3):
                            if balok[i] is not None:
                                terpilih = i
                                break

                    if not menang and not board.ada_langkah(balok):
                        game_over = True

    # ---- sedang mini game ----
    if minigame is not None:
        minigame.update()
        if minigame.selesai:
            if minigame.berhasil:
                for i in range(3):                     # hadiah: satu balok jadi bom
                    if balok[i] is not None:
                        balok[i] = Block(bom=True)
                        break
                pesan = "Mini game berhasil! Dapat balok bom"
            else:
                pesan = "Waktu habis! Tidak dapat bom"
            pesan_sampai = pygame.time.get_ticks() + 2500
            minigame = None
        else:
            minigame.gambar(layar)
            pygame.display.flip()
            continue                                   # lewati gambar papan

    layar.fill(WARNA_BG)
    board.gambar(layar, WARNA_KOSONG, WARNA_ISI)

    mx, my = pygame.mouse.get_pos()
    block_pilihan = balok[terpilih]

    if menyeret and block_pilihan is not None and my < LEBAR_PAPAN:
        baris, kolom = board.kotak_dari_posisi(mx, my)
        board.gambar_bayangan(layar, block_pilihan, baris, kolom)

    if buta_sisa > 0:
        setengah = LEBAR_PAPAN // 2
        if sisi_buta == "kiri":
            area = pygame.Rect(0, 0, setengah, LEBAR_PAPAN)
        elif sisi_buta == "kanan":
            area = pygame.Rect(setengah, 0, setengah, LEBAR_PAPAN)
        elif sisi_buta == "atas":
            area = pygame.Rect(0, 0, LEBAR_PAPAN, setengah)
        else:
            area = pygame.Rect(0, setengah, LEBAR_PAPAN, setengah)
        pygame.draw.rect(layar, (30, 20, 40), area)
        tb = font.render("Tertutup: " + str(buta_sisa) + " langkah", True, (200, 180, 220))
        layar.blit(tb, (area.centerx - tb.get_width() // 2, area.centery - tb.get_height() // 2))

    for i in range(3):
        if balok[i] is not None and not (menyeret and i == terpilih):
            balok[i].gambar(layar, i * LEBAR_SLOT + 25, LEBAR_PAPAN + 15, 30, WARNA_ISI)
        if i == terpilih:
            pygame.draw.rect(layar, WARNA_TEKS,
                             (i * LEBAR_SLOT + 5, LEBAR_PAPAN + 5, LEBAR_SLOT - 10, 100), 3)

    if menyeret and block_pilihan is not None:
        block_pilihan.gambar(layar, mx - UKURAN_KOTAK // 2, my - UKURAN_KOTAK // 2,
                             UKURAN_KOTAK, WARNA_ISI)

    teks = font.render("Skor: " + str(skor) + "   Permata: " + str(board.permata_terkumpul), True, WARNA_TEKS)
    layar.blit(teks, (20, LEBAR_PAPAN + 112))

    if boss is not None:
        boss.gambar(layar, 20, LEBAR_PAPAN + 155, LEBAR_PAPAN - 40, 28)

    if pygame.time.get_ticks() < pesan_sampai:
        t = font.render(pesan, True, (255, 255, 255))
        latar = pygame.Rect(LEBAR_PAPAN // 2 - t.get_width() // 2 - 12, 14, t.get_width() + 24, t.get_height() + 12)
        pygame.draw.rect(layar, (120, 30, 60), latar, border_radius=8)
        layar.blit(t, (latar.x + 12, latar.y + 6))

    if game_over or menang:
        gelap = pygame.Surface((LEBAR_PAPAN, TINGGI_LAYAR))
        gelap.set_alpha(170)
        gelap.fill((40, 10, 30))
        layar.blit(gelap, (0, 0))
        if menang:
            judul = "BOSS KALAH!"
        else:
            judul = "GAME OVER"
        t1 = font_besar.render(judul, True, (255, 255, 255))
        t2 = font.render("Skor: " + str(skor), True, (255, 255, 255))
        t3 = font.render("Tekan R untuk main lagi", True, (255, 255, 255))
        layar.blit(t1, (LEBAR_PAPAN // 2 - t1.get_width() // 2, 220))
        layar.blit(t2, (LEBAR_PAPAN // 2 - t2.get_width() // 2, 300))
        layar.blit(t3, (LEBAR_PAPAN // 2 - t3.get_width() // 2, 350))

    pygame.display.flip()

pygame.quit()
