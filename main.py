import pygame
from board import Board
from block import Block

pygame.init()

UKURAN_KOTAK = 60
JUMLAH = 8
LEBAR_PAPAN = UKURAN_KOTAK * JUMLAH
TINGGI_AREA_BALOK = 150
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
skor = 0
balok = buat_tiga_balok()
terpilih = 0
menyeret = False             # True selama balok sedang diseret
game_over = False

jalan = True
while jalan:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            jalan = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                board.reset()
                skor = 0
                balok = buat_tiga_balok()
                terpilih = 0
                menyeret = False
                game_over = False

        # ---- mouse DITEKAN: mulai menyeret balok dari area bawah ----
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not game_over:
            mx, my = event.pos
            if my >= LEBAR_PAPAN:
                slot = mx // LEBAR_SLOT
                if balok[slot] is not None:
                    terpilih = slot
                    menyeret = True

        # ---- mouse DILEPAS: coba pasang balok di papan ----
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

                    balok[terpilih] = None

                    if balok == [None, None, None]:
                        balok = buat_tiga_balok()
                        terpilih = 0
                    else:
                        for i in range(3):
                            if balok[i] is not None:
                                terpilih = i
                                break

                    if not board.ada_langkah(balok):
                        game_over = True

    layar.fill(WARNA_BG)
    board.gambar(layar, WARNA_KOSONG, WARNA_ISI)

    mx, my = pygame.mouse.get_pos()
    block_pilihan = balok[terpilih]

    # bayangan di papan, hanya saat sedang menyeret
    if menyeret and block_pilihan is not None and my < LEBAR_PAPAN:
        baris, kolom = board.kotak_dari_posisi(mx, my)
        board.gambar_bayangan(layar, block_pilihan, baris, kolom)

    # 3 balok di area bawah (balok yang sedang diseret disembunyikan dari sini)
    for i in range(3):
        if balok[i] is not None and not (menyeret and i == terpilih):
            balok[i].gambar(layar, i * LEBAR_SLOT + 25, LEBAR_PAPAN + 15, 30, WARNA_ISI)
        if i == terpilih:
            pygame.draw.rect(layar, WARNA_TEKS,
                             (i * LEBAR_SLOT + 5, LEBAR_PAPAN + 5, LEBAR_SLOT - 10, 100), 3)

    # balok yang sedang diseret, mengikuti mouse
    if menyeret and block_pilihan is not None:
        block_pilihan.gambar(layar, mx - UKURAN_KOTAK // 2, my - UKURAN_KOTAK // 2,
                             UKURAN_KOTAK, WARNA_ISI)

    teks = font.render("Skor: " + str(skor) + "   Permata: " + str(board.permata_terkumpul), True, WARNA_TEKS)
    layar.blit(teks, (20, LEBAR_PAPAN + 112))

    if game_over:
        gelap = pygame.Surface((LEBAR_PAPAN, LEBAR_PAPAN + TINGGI_AREA_BALOK))
        gelap.set_alpha(170)
        gelap.fill((40, 10, 30))
        layar.blit(gelap, (0, 0))
        t1 = font_besar.render("GAME OVER", True, (255, 255, 255))
        t2 = font.render("Skor: " + str(skor), True, (255, 255, 255))
        t3 = font.render("Tekan R untuk main lagi", True, (255, 255, 255))
        layar.blit(t1, (LEBAR_PAPAN // 2 - t1.get_width() // 2, 220))
        layar.blit(t2, (LEBAR_PAPAN // 2 - t2.get_width() // 2, 300))
        layar.blit(t3, (LEBAR_PAPAN // 2 - t3.get_width() // 2, 350))

    pygame.display.flip()

pygame.quit()