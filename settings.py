TITLE = "BoomSquare"
FPS = 60

UKURAN_KOTAK = 60
JUMLAH = 8

LEBAR_PAPAN = UKURAN_KOTAK * JUMLAH
TINGGI_AREA_BALOK = 195
TINGGI_LAYAR = LEBAR_PAPAN + TINGGI_AREA_BALOK
LEBAR_SLOT = LEBAR_PAPAN // 3

#warna dasar
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (180, 180, 180)

#warna dunia
THEMES = {

    "Candy": {
        "background": (255, 240, 245),
        "empty": (255, 214, 224),
        "block": (255, 105, 150),
        "block_2": (153, 204, 255),
        "block_3": (255, 225, 120),
        "obstacle": (220, 180, 200),
        "text": (120, 40, 70)
    },

    "Ocean": {
        "background": (210, 245, 245),
        "empty": (185, 230, 235),
        "block": (65, 150, 220),
        "block_2": (70, 205, 190),
        "block_3": (110, 225, 235),
        "obstacle": (100, 160, 190),
        "text": (30, 75, 100)
    },

    "Forest": {
        "background": (225, 240, 215),
        "empty": (195, 220, 180),
        "block": (100, 170, 100),
        "block_2": (145, 105, 65),
        "block_3": (175, 205, 120),
        "obstacle": (110, 90, 65),
        "text": (45, 80, 45)
    },

    "Lava": {
        "background": (55, 35, 35),
        "empty": (100, 55, 45),
        "block": (230, 75, 45),
        "block_2": (255, 150, 40),
        "block_3": (255, 205, 80),
        "obstacle": (120, 50, 35),
        "text": (255, 240, 220)
    },

    "Galaxy": {
        "background": (30, 20, 65),
        "empty": (65, 50, 100),
        "block": (180, 80, 255),
        "block_2": (65, 130, 255),
        "block_3": (220, 100, 255),
        "obstacle": (80, 65, 120),
        "text": (245, 235, 255)
    }

}


DEFAULT_THEME = "Candy"

# Warna yang digunakan saat game pertama kali dijalankan
WARNA_BG = THEMES[DEFAULT_THEME]["background"]
WARNA_KOSONG = THEMES[DEFAULT_THEME]["empty"]
WARNA_ISI = THEMES[DEFAULT_THEME]["block"]
WARNA_TEKS = THEMES[DEFAULT_THEME]["text"]
