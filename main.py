import pygame
from board import Board
from block import Block
from boss import Boss

pygame.init()

MODE_BOSS = True             # True = ada boss (untuk mencoba). False = game biasa

UKURAN_KOTAK = 60
JUMLAH = 8
LEBAR_PAPAN = UKURAN_KOTAK * JUMLAH
TINGGI_AREA_BALOK = 195
LEBAR_SLOT = LEBAR_PAPAN // 3
WARNA_BG = (255, 240, 245)
WARNA_KOSONG = (255, 214, 224)
WARNA_ISI = (255, 105, 150)
WARNA_TEKS = (120, 40, 70)

layar = pygame.display.set_mode((LEBAR_PAPAN, LEBAR_PAPAN + TINGGI_AREA_BALOK))
pygame.display.set_caption("BlockPop")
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
pesan = ""                   # pesan skill boss yang tampil sebentar
pesan_sampai = 0             # waktu (milidetik) pesan harus hilang

jalan = True
while jalan:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            jalan = False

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

        # mouse ditekan: mulai menyeret balok dari area bawah
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not game_over and not menang:
            mx, my = event.pos
            if my >= LEBAR_PAPAN and my < LEBAR_PAPAN + 110:
                slot = mx // LEBAR_SLOT
                if balok[slot] is not None:
                    terpilih = slot
                    menyeret = True

        # mouse dilepas: coba pasang balok
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and menyeret:
            menyeret = False
            mx, my = event.pos
            if my < LEBAR_PAPAN:
                baris, kolom = board.kotak_dari_posisi(mx, my)
                block_dipilih = balok[terpilih]
                if block_dipilih is not None and board.bisa_ditaruh(block_dipilih, baris, kolom):
                    garis = board.taruh(block_dipilih, baris, kolom)
                    skor += block_dipilih.jumlah_kotak()

                    if garis > 0:
                        tambah = garis * 100
                        if garis >= 2:
                            tambah = int(tambah * 1.5)
                        skor += tambah

                        # serang boss
                        if boss is not None:
                            skill = boss.serang(garis)
                            if skill == "rintangan":
                                board.tambah_rintangan_acak(3)
                                pesan = "Boss: rintangan muncul!"
                            elif skill == "blindness":
                                pesan = "Boss: blindness! (belum dibuat)"
                            elif skill == "minigame":
                                pesan = "Boss: minigame! (belum dibuat)"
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

    layar.fill(WARNA_BG)
    board.gambar(layar, WARNA_KOSONG, WARNA_ISI)

    mx, my = pygame.mouse.get_pos()
    block_pilihan = balok[terpilih]

    if menyeret and block_pilihan is not None and my < LEBAR_PAPAN:
        baris, kolom = board.kotak_dari_posisi(mx, my)
        board.gambar_bayangan(layar, block_pilihan, baris, kolom)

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

    # HP bar boss
    if boss is not None:
        boss.gambar(layar, 20, LEBAR_PAPAN + 155, LEBAR_PAPAN - 40, 28)

    # pesan skill boss (tampil 2 detik)
    if pygame.time.get_ticks() < pesan_sampai:
        t = font.render(pesan, True, (255, 255, 255))
        latar = pygame.Rect(LEBAR_PAPAN // 2 - t.get_width() // 2 - 12, 14, t.get_width() + 24, t.get_height() + 12)
        pygame.draw.rect(layar, (120, 30, 60), latar, border_radius=8)
        layar.blit(t, (latar.x + 12, latar.y + 6))

    if game_over or menang:
        gelap = pygame.Surface((LEBAR_PAPAN, LEBAR_PAPAN + TINGGI_AREA_BALOK))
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