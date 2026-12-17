"""
BoomSquare v8: Abyssal Boss Edition (All-in-One Standalone)
Berisi:
  - BoomSquare Core + Boss 50 HP (Marah di <= 25 HP, Blindness Lebih Gelap,
    Boss Non-Interaktif & Meledak Lalu Menghilang di 0 HP)
  - Logo Resmi BoomSquare Tertanam Langsung (Home, Loading, Header & Taskbar PC)
  - Transisi Candy -> Ocean  : Minigame Matematika (asli)
  - Transisi Ocean -> Forest : Minigame Tebak Gambar (Lautan)
  - Transisi Forest -> Lava  : Minigame Tebak Brand (Jungle)
  - Transisi Lava -> Galaxy  : Minigame Memory Card (Normal)
  - Khusus Boss (HP <= 12)   : Minigame Memory Card (Nightmare)
  - Proteksi Subsistem Pygame & Stabilitas Window Tkinter (termasuk saat Fullscreen)

Jalankan langsung: python main.py
"""

import io #mengolah data input dan output dalam bentuk aliran data (stream)
import math #melakukan operasi matematika, seperti akar, pembulatan, dan trigonometri
import os #berinteraksi dengan sistem operasi, misalnya mengakses file dan folder
import random #menghasilkan angka atau pilihan secara acak
import struct #mengolah data biner dengan format tertentu
import sys #mengakses fungsi dan informasi sistem Python
import tempfile #membuat file atau folder sementara
import wave #membaca dan menulis file audio berformat WAV

import data_manager  #pengolahan file: save.json, highscore.txt, soal.csv

# Khusus PC (Windows): pisahkan AppUserModelID agar ikon BoomSquare tampil di Taskbar
if sys.platform.startswith("win"):
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("BoomSquare.v8.BossEdition.App")
    except Exception:
        pass

try:
    import pygame
except ImportError:
    print("Pygame belum terpasang! Jalankan perintah berikut di terminal:")
    print("    python -m pip install pygame")
    print("atau untuk Python 3.13/3.14:")
    print("    python -m pip install pygame-ce")
    input("\nTekan Enter untuk keluar...")
    sys.exit(1)


#KONSTANTA, KONFIGURASI BOSS & TEMA BOOMSQUARE
TITLE = "BoomSquare v8: Abyssal Boss Edition"
FPS = 60

UKURAN_KOTAK = 60
JUMLAH = 8

LEBAR_PAPAN = UKURAN_KOTAK * JUMLAH             # 480
TINGGI_AREA_BALOK = 195
TINGGI_LAYAR = LEBAR_PAPAN + TINGGI_AREA_BALOK  # 675
LEBAR_SLOT = LEBAR_PAPAN // 3                   # 160

#Konfigurasi Boss Battle (50 HP, Marah tepat saat HP <= 25)
BOSS_MAX_HP = 50
BOSS_RAGE_THRESHOLD = 25   # Boss langsung memasuki Fase Marah saat HP <= 25

#Konfigurasi Eclipse Blindness (Kegelapan Lebih Pekat + Senter Kursor Lebih Sempit)
BLIND_ALPHA_NORMAL = 254   # Nyaris hitam pekat total di luar sorotan kursor
BLIND_ALPHA_ENRAGED = 255  # Hitam pekat absolut (100% gelap) saat Boss marah (HP <= 25)
LIGHT_RADIUS_NORMAL = 86
LIGHT_CORE_NORMAL = 36
LIGHT_RADIUS_ENRAGED = 64
LIGHT_CORE_ENRAGED = 24

# Warna dasar
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (180, 180, 180)
GOLD = (255, 208, 70)
CRIMSON = (235, 48, 78)
ORANGE_FIRE = (255, 122, 45)
CYAN_GLOW = (72, 225, 255)
PURPLE_VOID = (165, 85, 255)

# Warna dunia
THEMES = {
    "Candy": {
        "background": (255, 240, 245),
        "empty": (255, 214, 224),
        "block": (255, 105, 150),
        "block_2": (153, 204, 255),
        "block_3": (255, 225, 120),
        "obstacle": (220, 180, 200),
        "text": (120, 40, 70),
    },
    "Ocean": {
        "background": (210, 245, 245),
        "empty": (185, 230, 235),
        "block": (65, 150, 220),
        "block_2": (70, 205, 190),
        "block_3": (110, 225, 235),
        "obstacle": (100, 160, 190),
        "text": (30, 75, 100),
    },
    "Forest": {
        "background": (225, 240, 215),
        "empty": (195, 220, 180),
        "block": (100, 170, 100),
        "block_2": (145, 105, 65),
        "block_3": (175, 205, 120),
        "obstacle": (110, 90, 65),
        "text": (45, 80, 45),
    },
    "Lava": {
        "background": (55, 35, 35),
        "empty": (100, 55, 45),
        "block": (230, 75, 45),
        "block_2": (255, 150, 40),
        "block_3": (255, 205, 80),
        "obstacle": (120, 50, 35),
        "text": (255, 240, 220),
    },
    "Galaxy": {
        "background": (30, 20, 65),
        "empty": (65, 50, 100),
        "block": (180, 80, 255),
        "block_2": (65, 130, 255),
        "block_3": (220, 100, 255),
        "obstacle": (80, 65, 120),
        "text": (245, 235, 255),
    },
}

DEFAULT_THEME = "Candy"

WARNA_BG = THEMES[DEFAULT_THEME]["background"]
WARNA_KOSONG = THEMES[DEFAULT_THEME]["empty"]
WARNA_ISI = THEMES[DEFAULT_THEME]["block"]
WARNA_TEKS = THEMES[DEFAULT_THEME]["text"]

# Aturan map: tiap 2 level berganti map (Total 10 Level)
THEME_ORDER = ["Candy", "Ocean", "Forest", "Lava", "Galaxy"]
LEVELS_PER_MAP = 2
TOTAL_LEVELS = len(THEME_ORDER) * LEVELS_PER_MAP

# True = aktifkan Boss di semua stage. False = Boss khusus Stage 10
MODE_BOSS = False

#menentukan target skor pemain tiap level
LEVEL_TARGETS = {
    1: 250,
    2: 350,
    3: 450,
    4: 550,
    5: 650,
    6: 750,
    7: 850,
    8: 950,
    9: 1100,
    10: 1300,
}

#menentukan langkah pemain tiap level
LEVEL_MOVES = {
    1: 20,
    2: 22,
    3: 22,
    4: 24,
    5: 25,
    6: 26,
    7: 27,
    8: 28,
    9: 28,
    10: 120,
}

BOSS_INITIAL_OBSTACLES = [(2, 3), (2, 4), (5, 1), (6, 6)] #menentukan posisi awal rintangan
JUMLAH_PERMATA_STAGE = 3 #menentukan jumlah permata yang harus dikumpulkan dalam satu stage

# Bentuk balok tetap (tidak bisa diputar - konsep drag and drop murni)
BLOCK_SHAPES = [
    [(0, 0)],
    [(0, 0), (1, 0)],
    [(0, 0), (0, 1)],
    [(0, 0), (1, 0), (2, 0)],
    [(0, 0), (0, 1), (0, 2)],
    [(0, 0), (1, 0), (2, 0), (3, 0)],
    [(0, 0), (0, 1), (0, 2), (0, 3)],
    [(0, 0), (1, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (0, 1)],
    [(0, 0), (1, 0), (1, 1)],
    [(0, 0), (0, 1), (1, 1)],
    [(1, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (0, 1)],
    [(0, 0), (1, 0), (2, 0), (2, 1)],
    [(0, 0), (0, 1), (0, 2), (1, 2)],
    [(1, 0), (1, 1), (1, 2), (0, 2)],
    [(0, 0), (1, 0), (2, 0), (1, 1)],
    [(1, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (1, 1), (2, 1)],
    [(1, 0), (2, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2)],
]

#menyimpan informasi mini game pada setiap perpindahan tema dan mengatur mini game
TRANSITION_MINIGAME_INFO = {
    ("Candy", "Ocean"): {
        "kind": "matematika",
        "title": "Minigame: Matematika",
        "desc": "Jawab soal +, -, x sebanyak mungkin (45 detik)",
        "durasi": 45,
        "target": 5,
        "tingkat": 2,
    },
    ("Ocean", "Forest"): {
        "kind": "tebak_gambar",
        "title": "Minigame: Tebak Gambar (Lautan)",
        "desc": "Tebak gambar tema lautan sebelum waktu habis",
    },
    ("Forest", "Lava"): {
        "kind": "tebak_brand",
        "title": "Minigame: Tebak Brand (Jungle)",
        "desc": "Tebak logo brand terkenal di tengah hutan",
    },
    ("Lava", "Galaxy"): {
        "kind": "memory_normal",
        "title": "Minigame: Memory Card (Normal)",
        "desc": "Cocokkan 10 pasang simbol untuk membuka Galaxy",
    },
}

#menyimpan daftar mini game yang dapat dipilih secara acak ketika pemain menghadapi boss pada level terakhir BoomSquare
BOSS_RANDOM_MINIGAME_POOL = [
    {
        "kind": "matematika",
        "title": "BOSS BLIND TRIAL: Matematika",
        "desc": "Jawab soal dalam kegelapan! Sorot dengan kursor!",
        "durasi": 45,
        "target": 5,
        "tingkat": 2,
    },
    {
        "kind": "tebak_gambar",
        "title": "BOSS BLIND TRIAL: Tebak Gambar",
        "desc": "Tebak gambar dalam kegelapan! Sorot dengan kursor!",
    },
    {
        "kind": "tebak_brand",
        "title": "BOSS BLIND TRIAL: Tebak Brand",
        "desc": "Tebak logo brand dalam kegelapan! Sorot dengan kursor!",
    },
    {
        "kind": "memory_normal",
        "title": "BOSS BLIND TRIAL: Memory Card",
        "desc": "Cocokkan kartu dalam kegelapan! Sorot dengan kursor!",
    },
    {
        "kind": "memory_nightmare",
        "title": "BOSS BLIND TRIAL: Memory Nightmare",
        "desc": "Cocokkan kartu Nightmare dalam kegelapan!",
    },
]

#menentukan tema yang digunakan berdasarkan level pemain
def get_theme_for_level(level: int) -> str:
    idx = max(0, min(len(THEME_ORDER) - 1, (level - 1) // LEVELS_PER_MAP))
    return THEME_ORDER[idx]

#memeriksa apakah level tersebut merupakan level terakhir
def is_map_final_level(level: int) -> bool:
    return level % LEVELS_PER_MAP == 0

#memeriksa apakah level tersebut ada perpindahan tema
def has_map_transition_after(level: int) -> bool:
    return is_map_final_level(level) and level < TOTAL_LEVELS

#menentukan pasangan tema sebelum dan sesudah perpindahan
def get_transition_pair(level: int):
    if not has_map_transition_after(level):
        return None
    return (get_theme_for_level(level), get_theme_for_level(level + 1))

#membatasi nilai warna RGB agar tetap berada dalam rentang yang valid
def clamp_rgb(r, g, b):
    return (max(0, min(255, int(r))), max(0, min(255, int(g))), max(0, min(255, int(b))))

#mengubah tingkat kecerahan warna
def tint(color, delta):
    return clamp_rgb(color[0] + delta, color[1] + delta, color[2] + delta)

#memeriksa apakah warna tersebut merupakan warna gelap
def is_dark(color):
    return (color[0] * 0.299 + color[1] * 0.587 + color[2] * 0.114) < 128

#membuat dan memilih jenis huruf yang digunakan dalam permainan
def make_font(size: int, bold: bool = True):
    for name in ("segoeui", "arial", "dejavusans", "helvetica"):
        try:
            f = pygame.font.SysFont(name, size, bold=bold)
            if f:
                return f
        except Exception:
            pass
    return pygame.font.Font(None, size + 4)

#menggambar objek berbentuk persegi atau persegi panjang dengan penanganan perbedaan dukungan fitur
def draw_rect_safe(surf, color, rect, width=0, border_radius=0):
    try:
        pygame.draw.rect(surf, color, rect, width=width, border_radius=border_radius)
    except TypeError:
        pygame.draw.rect(surf, color, rect, width)

#menentukan lokasi file aset yang dibutuhkan permainan
def resource_path(rel):
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, rel)

# LOGO RESMI BOOMSQUARE & IKON TASKBAR PC
LOGO_PIXEL_BOOM = [
    "######....#####....#####...##...##",
    "##...##..##...##..##...##..###.###",
    "##...##..##...##..##...##..#######",
    "######...##...##..##...##..##.#.##",
    "##...##..##...##..##...##..##...##",
    "##...##..##...##..##...##..##...##",
    "######....#####....#####...##...##",
]

LOGO_PIXEL_SQUARE = [
    ".#####....#####...##...##...###...######...#######",
    "##...##..##...##..##...##..##.##..##...##..##.....",
    "##.......##...##..##...##.##...##.##...##..##.....",
    ".#####...##...##..##...##.##...##.######...#####..",
    ".....##..##.#.##..##...##.#######.##..##...##.....",
    "##...##..##..##...##...##.##...##.##...##..##.....",
    ".#####....####.#...#####..##...##.##...##..#######",
]

LOGO_WORLD_SQUARES = [
    (244, 173, 198),  # Candy Pink
    (43, 129, 211),   # Ocean Blue
    (77, 149, 99),    # Forest Green
    (217, 60, 59),    # Lava Red
    (135, 65, 245),   # Galaxy Purple
]

#menggambar tulisan dengan gaya pixel art
def _draw_pixel_word(surf, rows, center_x, center_y, target_w, target_h):
    num_rows = len(rows)
    num_cols = max(len(r) for r in rows)
    px_w = target_w / num_cols
    px_h = target_h / num_rows
    start_x = center_x - target_w / 2.0
    start_y = center_y - target_h / 2.0

  #menentukan warna tulisan
    left_col = (255, 213, 101)
    right_col = (253, 159, 97)

  #membaca pola pixel art
    for r_idx, row in enumerate(rows):
        for c_idx, ch in enumerate(row):
            if ch == "#":
                t = c_idx / max(1, num_cols - 1) #menghasilkan gradasi warna
                col = (
                    int(left_col[0] + (right_col[0] - left_col[0]) * t),
                    int(left_col[1] + (right_col[1] - left_col[1]) * t),
                    int(left_col[2] + (right_col[2] - left_col[2]) * t),
                )
                x0 = int(round(start_x + c_idx * px_w)) #menggambar setiap piksel pada layar
                y0 = int(round(start_y + r_idx * px_h))
                x1 = int(round(start_x + (c_idx + 1) * px_w))
                y1 = int(round(start_y + (r_idx + 1) * px_h))
                pygame.draw.rect(surf, col, pygame.Rect(x0, y0, max(1, x1 - x0), max(1, y1 - y0)))

#menyimpan data logo BoomSquare di dalam kode program
EMBEDDED_BOOMSQUARE_LOGO_ZLIB_B64 = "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"
_EMBEDDED_LOGO_BASE_SURFACE = None #menyediakan tempat penyimpanan sementara untuk gambar logo

#mengambil gambar logo yang tersimpan di dalam kode
def _get_embedded_logo_surface():
    global _EMBEDDED_LOGO_BASE_SURFACE
    if _EMBEDDED_LOGO_BASE_SURFACE is not None:
        return _EMBEDDED_LOGO_BASE_SURFACE
    try: #mengembalikan data logo ke bentuk gambar
        import base64 as _logo_b64
        import zlib as _logo_zlib
        raw_png = _logo_zlib.decompress(_logo_b64.b64decode(EMBEDDED_BOOMSQUARE_LOGO_ZLIB_B64))
        surf = pygame.image.load(io.BytesIO(raw_png), "boomsquare_logo.png") #memuat dan menyimpan gambar logo
        _EMBEDDED_LOGO_BASE_SURFACE = surf
        return surf
    except Exception: #menangani kegagalan pemuatan logo
        return None

#mengatur ukuran gambar logo dan bentuk sudutnya
def _scale_and_round_logo(loaded: pygame.Surface, size: int, rounded: bool) -> pygame.Surface:
    if pygame.display.get_surface() is not None: #menyesuaikan format gambar agar dapat ditampilkan dengan dukungan transparansi
        try:
            loaded = loaded.convert_alpha()
        except Exception:
            pass
    try: #mengubah ukuran gambar logo
        scaled = pygame.transform.smoothscale(loaded, (size, size))
    except Exception:
        scaled = pygame.transform.scale(loaded, (size, size))
    if rounded: #membuat area pembatas dengan sudut membulat
        mask_surf = pygame.Surface((size, size), pygame.SRCALPHA)
        draw_rect_safe(mask_surf, (255, 255, 255, 255), (0, 0, size, size), border_radius=max(12, size // 8))
        out = pygame.Surface((size, size), pygame.SRCALPHA) #menghasilkan gambar logo dengan sudut membulat
        out.blit(scaled, (0, 0))
        out.blit(mask_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        return out
    return scaled #mengembalikan gambar logo tanpa sudut membulat jika pilihan rounded bernilai salah

#membuat gambar logo BoomSquare dengan ukuran dan bentuk yang dapat diatur
def create_boomsquare_logo_surface(size: int = 256, rounded: bool = False) -> pygame.Surface:
    for candidate in ("boomsquare_logo.png", "1.jpg", os.path.join("assets", "logo.png")): #mencari file logo di beberapa lokasi
        full_p = resource_path(candidate)
        if os.path.exists(full_p):
            try: #memuat dan menyesuaikan logo dari file
                loaded = pygame.image.load(full_p)
                return _scale_and_round_logo(loaded, size, rounded)
            except Exception:
                pass

  #membuat bidang dasar logo dan menentukan warna serta bentuk sudutnya
    embedded_logo = _get_embedded_logo_surface()
    if embedded_logo is not None:
        try:
            return _scale_and_round_logo(embedded_logo, size, rounded)
        except Exception:
            pass
#menyiapkan tampilan logo alternatif
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    outer_bg = (244, 236, 224)
    inner_bg = (249, 243, 236)
    border_col = (153, 145, 134)
    rad = max(12, size // 8) if rounded else 0

  #membuat bingkai luar dan bagian dalam logo
    draw_rect_safe(surf, outer_bg, pygame.Rect(0, 0, size, size), border_radius=rad)

    inset = max(4, int(round(size * 0.108)))
    inner_rect = pygame.Rect(inset, inset, size - inset * 2, size - inset * 2)
    inner_rad = max(6, rad - inset // 2) if rounded else 0
    draw_rect_safe(surf, inner_bg, inner_rect, border_radius=inner_rad)
    draw_rect_safe(surf, border_col, inner_rect, width=max(1, size // 128), border_radius=inner_rad)

  #mengatur ukuran, jarak, dan posisi kotak-kotak warna pada logo
    sq_size = max(3, int(round(size * 0.088)))
    sq_gap = max(2, int(round(size * 0.032)))
    total_row_w = 5 * sq_size + 4 * sq_gap
    row_start_x = (size - total_row_w) // 2
    top_sq_y = int(round(size * 0.228))
    bot_sq_y = int(round(size * 0.684))

  #menggambar kotak-kotak berwarna sebagai elemen visual logo
    for i, sq_col in enumerate(LOGO_WORLD_SQUARES):
        sx = row_start_x + i * (sq_size + sq_gap)
        pygame.draw.rect(surf, sq_col, pygame.Rect(sx, top_sq_y, sq_size, sq_size))
        pygame.draw.rect(surf, sq_col, pygame.Rect(sx, bot_sq_y, sq_size, sq_size))

  #menampilkan tulisan BOOM dan SQUARE pada logo
    _draw_pixel_word(surf, LOGO_PIXEL_BOOM, size / 2.0, size * 0.428, size * 0.405, size * 0.084)
    _draw_pixel_word(surf, LOGO_PIXEL_SQUARE, size / 2.0, size * 0.562, size * 0.575, size * 0.084)

    return surf

#membuat beberapa ukuran gambar logo untuk dijadikan ikon aplikasi Windows
def _build_windows_ico_bytes(sizes=(16, 32, 48, 64, 128)) -> bytes:
    png_blobs = []
    for sz in sizes:
        s = create_boomsquare_logo_surface(sz, rounded=False)
        buf = io.BytesIO()
        pygame.image.save(s, buf, "PNG")
        png_blobs.append((sz, buf.getvalue()))

  #menyiapkan struktur data untuk menyusun beberapa gambar PNG menjadi satu berkas ikon .ico
    count = len(png_blobs)
    header = struct.pack("<HHH", 0, 1, count)
    offset = 6 + count * 16
    entries = bytearray()
    payload = bytearray()

  #menggabungkan seluruh ukuran gambar menjadi satu data ikon Windows
    for sz, blob in png_blobs:
        dim = 0 if sz >= 256 else sz
        entries.extend(struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(blob), offset))
        payload.extend(blob)
        offset += len(blob)

    return bytes(header + entries + payload)

#memasang logo BoomSquare sebagai ikon jendela aplikasi
def apply_pc_window_and_taskbar_icon():
    try:
        icon_64 = create_boomsquare_logo_surface(64, rounded=False)
        pygame.display.set_icon(icon_64)
    except Exception:
        pass

  #memeriksa sistem operasi yang digunakan
    if not sys.platform.startswith("win"):
        return
      
#mengambil informasi jendela aplikasi Windows
    try:
        import ctypes
        wm_info = pygame.display.get_wm_info()
        hwnd = wm_info.get("window")
        if not hwnd:
            return
          
#menyimpan ikon BoomSquare dalam format .ico pada folder sementara Windows    
        ico_path = os.path.join(tempfile.gettempdir(), "boomsquare_app_taskbar_merged.ico")
        with open(ico_path, "wb") as f:
            f.write(_build_windows_ico_bytes())

      #menyiapkan konstanta dan akses ke fungsi Windows untuk mengatur ikon aplikasi
        user32 = ctypes.windll.user32
        IMAGE_ICON = 1
        LR_LOADFROMFILE = 0x00000010
        LR_DEFAULTSIZE = 0x00000040
        WM_SETICON = 0x0080
        ICON_SMALL = 0
        ICON_BIG = 1

      #memuat ikon BoomSquare dalam dua ukuran berbeda
        hicon_big = user32.LoadImageW(0, ico_path, IMAGE_ICON, 64, 64, LR_LOADFROMFILE)
        hicon_small = user32.LoadImageW(0, ico_path, IMAGE_ICON, 32, 32, LR_LOADFROMFILE)
        if not hicon_big: #menyediakan alternatif apabila ikon gagal dimuat
            hicon_big = user32.LoadImageW(0, ico_path, IMAGE_ICON, 0, 0, LR_LOADFROMFILE | LR_DEFAULTSIZE)
        if not hicon_small:
            hicon_small = hicon_big

      #memasang ikon kecil dan besar pada jendela aplikasi BoomSquare
        if hicon_small:
            user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, hicon_small)
        if hicon_big:
            user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, hicon_big)
    except Exception: #mencegah program berhenti apabila terjadi kesalahan saat pengaturan ikon
        pass

# 2) SOUND MANAGER
#menentukan folder dan format file audio yang digunakan
SOUND_DIR = os.path.join("assets", "sounds")
EXTENSIONS = (".ogg", ".mp3", ".wav")

#menentukan jenis audio dan tingkat volume masing-masing suara
SFX_VOLUMES = {
    "click": 0.6,
    "place": 0.8,
    "clear": 0.8,
    "levelup": 0.9,
    "minigame": 0.8,
    "correct": 0.8,
    "wrong": 0.8,
    "win": 0.9,
    "gameover": 0.9,
}
MUSIC_NAMES = ("bgm", "boss")
_RATE = 11025

#menghasilkan suara berdasarkan frekuensi, durasi, volume, dan bentuk gelombang tertentu
def _tone(f0, f1, dur, vol=0.5, shape="sine", decay=3.0): 
    n = int(_RATE * dur)
    out, phase = [], 0.0
    inv_rate = (2.0 * math.pi) / _RATE
    for i in range(n):
        t = i / n
        phase += (f0 + (f1 - f0) * t) * inv_rate
        s = math.sin(phase)
        if shape == "square":
            s = 0.6 if s >= 0 else -0.6
        env = math.exp(-decay * t) * (1.0 if i >= 40 else i / 40.0)
        out.append(s * env * vol)
    return out

#menggabungkan beberapa nada menjadi satu rangkaian suara
def _seq(notes, dur, vol=0.45, shape="sine", decay=2.0):
    out = []
    for f in notes:
        out.extend(_tone(f, f, dur, vol, shape, decay))
    return out

#menyimpan hasil suara digital ke dalam file WAV
def _write(path, samples):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(_RATE)
        w.writeframes(
            b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)) for s in samples)
        )

#membuat musik latar dengan menggabungkan nada melodi dan bass
def _music_loop(melody_notes, bass_notes, step, shape, seed):
    rnd = random.Random(seed)
    mel, bass = [], []
    for i in range(16):
        f = rnd.choice(melody_notes)
        mel.extend(_tone(f, f, step, 0.30, shape, 2.5))
        b = bass_notes[(i // 4) % len(bass_notes)]
        bass.extend(_tone(b, b, step, 0.25, "sine", 1.5))
    return [a + b for a, b in zip(mel, bass)]

#membuat suara pengganti secara otomatis apabila file audio belum tersedia
def _build_placeholder(name):
    if name == "click":
        return _tone(900, 600, 0.05, 0.5, decay=5)
    if name == "place":
        return _tone(700, 250, 0.12, 0.6, decay=4)
    if name == "clear":
        return _seq((523, 659, 784, 1047), 0.09)
    if name == "levelup":
        return _seq((392, 523, 659, 784, 1047, 1319), 0.10)
    if name == "minigame":
        return _seq((440, 554, 440, 554, 659), 0.08, shape="square")
    if name == "correct":
        return _seq((659, 988), 0.11)
    if name == "wrong":
        return _seq((220, 165), 0.16, shape="square", decay=3)
    if name == "win":
        return _seq((523, 523, 523, 659, 784, 1047), 0.14)
    if name == "gameover":
        return _seq((400, 330, 260, 180, 110), 0.2, shape="square")
    if name == "bgm":
        return _music_loop((523, 587, 659, 784, 880), (131, 175, 196, 147), 0.25, "sine", 7)
    if name == "boss":
        return _music_loop((440, 523, 587, 659, 698), (110, 110, 131, 98), 0.15, "square", 3)
    return []

#membuat pengelola utama untuk seluruh sistem audio BoomSquare
class SoundManager:
    def __init__(self, music_volume=0.4, sfx_volume=1.0):
        self.music_volume = music_volume
        self.sfx_volume = sfx_volume
        self.muted = False
        self.current_music = None
        self.sfx = {}
        self.music_paths = {}
        self.audio_ready = False

      #mengaktifkan sistem audio Pygame
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(44100, -16, 2, 512)
            pygame.mixer.set_num_channels(16)
            self.audio_ready = True
        except Exception as e:
            print(f"[Audio] Berjalan dalam mode senyap ({e})")
            return

      #mencari, membuat, dan memuat file efek suara
        try:
            os.makedirs(SOUND_DIR, exist_ok=True)
            for name, vol in SFX_VOLUMES.items():
                path = self._find_or_create(name)
                if path and os.path.exists(path) and os.path.getsize(path) > 44:
                    try:
                        snd = pygame.mixer.Sound(path)
                        snd.set_volume(vol)
                        self.sfx[name] = snd
                    except Exception:
                        pass
            for n in MUSIC_NAMES: #mencari file musik bgm dan boss, kemudian menyimpan lokasi file tersebut, volume musik juga diatur berdasarkan nilai music_volume
                path = self._find_or_create(n)
                if path and os.path.exists(path) and os.path.getsize(path) > 44:
                    self.music_paths[n] = path
            pygame.mixer.music.set_volume(self.music_volume)
        except Exception as e:
            print(f"[Audio] Sebagian file audio dilewati ({e})")

  #mencari file audio yang sudah tersedia atau membuat file suara pengganti
    def _find_or_create(self, name):
        for ext in EXTENSIONS:
            p = resource_path(os.path.join(SOUND_DIR, name + ext))
            if os.path.exists(p) and os.path.getsize(p) > 44:
                return p
        p = os.path.join(SOUND_DIR, name + ".wav")
        try:
            _write(p, _build_placeholder(name))
            return p
        except Exception:
            return None

  #memutar efek suara berdasarkan nama yang dipanggil
    def play_sfx(self, name):
        if not self.audio_ready or self.muted or name not in self.sfx:
            return
        try:
            ch = self.sfx[name].play()
            if ch:
                ch.set_volume(self.sfx_volume)
        except Exception:
            pass

  #memutar musik latar sesuai kondisi permainan
    def play_music(self, name, loop=True, fade_ms=400):
        if not self.audio_ready or name not in self.music_paths:
            return
        try:
            if name == self.current_music and pygame.mixer.music.get_busy():
                return
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.fadeout(150)
            pygame.mixer.music.load(self.music_paths[name])
            pygame.mixer.music.set_volume(0 if self.muted else self.music_volume)
            try:
                pygame.mixer.music.play(-1 if loop else 0, fade_ms=fade_ms)
            except TypeError:
                pygame.mixer.music.play(-1 if loop else 0)
            self.current_music = name
        except Exception:
            pass

  #menghentikan musik latar secara bertahap
    def stop_music(self, fade_ms=400):
        if not self.audio_ready:
            return
        try:
            pygame.mixer.music.fadeout(fade_ms)
            self.current_music = None
        except Exception:
            pass

  #menjeda musik sementara
    def pause_music(self):
        if self.audio_ready:
            try:
                pygame.mixer.music.pause()
            except Exception:
                pass

  #melanjutkan musik yang sebelumnya dijeda
    def resume_music(self):
        if self.audio_ready:
            try:
                pygame.mixer.music.unpause()
            except Exception:
                pass

  #mengatur volume musik latar
    def set_music_volume(self, v):
        self.music_volume = max(0.0, min(1.0, v))
        if self.audio_ready and not self.muted:
            try:
                pygame.mixer.music.set_volume(self.music_volume)
            except Exception:
                pass

  #mengatur volume efek suara
    def set_sfx_volume(self, v):
        self.sfx_volume = max(0.0, min(1.0, v))

  #mengaktifkan atau menonaktifkan suara permainan
    def toggle_mute(self):
        self.muted = not self.muted
        if self.audio_ready:
            try:
                pygame.mixer.music.set_volume(0 if self.muted else self.music_volume)
                if self.muted:
                    pygame.mixer.stop()
            except Exception:
                pass
        return self.muted

  #menyediakan fungsi khusus untuk memanggil suara berdasarkan kejadian dalam permainan
    def background_music(self): self.play_music("bgm")
    def button_click(self): self.play_sfx("click")
    def block_placed(self): self.play_sfx("place")
    def block_cleared(self): self.play_sfx("clear")
    def level_up(self): self.play_sfx("levelup")
    def mini_game_start(self): self.play_sfx("minigame")
    def correct_answer(self): self.play_sfx("correct")
    def wrong_answer(self): self.play_sfx("wrong")
    def boss_battle(self): self.play_music("boss")
    def end_boss_battle(self): self.play_music("bgm")

  #mengatur audio ketika pemain berhasil memenangkan permainan
    def win(self):
        self.stop_music(250)
        self.play_sfx("win")

  #mengatur audio ketika permainan berakhir karena pemain kalah
    def game_over(self):
        self.stop_music(250)
        self.play_sfx("gameover")

# 3) MINIGAME PERGANTIAN MAP & SKILL BOSS: MATEMATIKA
class MiniGameMatematika: #membuat class yang mengatur seluruh mekanisme mini game matematika
    def __init__(self, lebar, tinggi, durasi=45, target=5, tingkat=2, sound=None, blind_mode=False):
        self.lebar = lebar #Menyimpan pengaturan awal mini game
        self.tinggi = tinggi
        self.durasi = durasi
        self.target = target
        self.tingkat = tingkat
        self.sound = sound
        self.blind_mode = blind_mode
        self.cursor_pos = (lebar // 2, tinggi // 2)
        self.darkness_mask = self._build_blind_mask(lebar, tinggi, 42, 98) if blind_mode else None
        self.font = pygame.font.SysFont("arial", 28) #menentukan jenis dan ukuran huruf yang digunakan dalam mini game
        self.font_besar = pygame.font.SysFont("arial", 64)
        self.font_blind = make_font(13, True)
        self.mulai = pygame.time.get_ticks() #mengatur kondisi awal permainan dan membuat soal pertama
        self.benar = 0
        self.ketikan = ""
        self.info = ""
        self.selesai = False
        self.berhasil = False
        self.timed_out = False
        self.last_soal = None
        self.buat_soal()

#membuat lapisan gelap yang digunakan dalam mode blind
    @staticmethod
    def _build_blind_mask(w, h, inner_r, outer_r):
        surf = pygame.Surface((w * 2, h * 2), pygame.SRCALPHA)
        surf.fill((0, 0, 2, 254))
        cx, cy = w, h
        steps = 40
        for i in range(steps, -1, -1): #membuat efek gelap secara bertahap di sekitar titik pusat
            t = i / steps
            r = int(inner_r + (outer_r - inner_r) * t)
            alpha = int(254 * (t ** 1.15))
            pygame.draw.circle(surf, (0, 0, 2, alpha), (cx, cy), r)
        pygame.draw.circle(surf, (0, 0, 0, 0), (cx, cy), inner_r)
        return surf

#menghitung sisa waktu yang dimiliki pemain
    def sisa_waktu(self):
        berlalu = (pygame.time.get_ticks() - self.mulai) / 1000
        return max(0, self.durasi - berlalu)

#menentukan jenis operasi dan rentang angka berdasarkan tingkat kesulitan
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

      #mengacak jenis operasi matematika yang akan diberikan
        for _ in range(12):
            opsi = list(daftar_op)
            random.shuffle(opsi)
            op_cand = random.choice(opsi)
            if op_cand == "x": #menentukan angka yang digunakan dalam soal
                a_cand = random.randint(2, 5 + 3 * self.tingkat)
                b_cand = random.randint(2, 9)
            else:
                a_cand = random.randint(1, maks)
                b_cand = random.randint(1, maks)
                if op_cand == "-" and b_cand > a_cand:
                    a_cand, b_cand = b_cand, a_cand
            if (op_cand, a_cand, b_cand) != self.last_soal:
                break

      #menyimpan soal dan menghitung jawaban yang benar
        self.op = op_cand
        self.a = a_cand
        self.b = b_cand
        self.last_soal = (self.op, self.a, self.b)

        if self.op == "+":
            self.jawaban = self.a + self.b
        elif self.op == "-":
            self.jawaban = self.a - self.b
        else:
            self.jawaban = self.a * self.b
        self.ketikan = ""

#memperbarui posisi kursor pemain
    def set_cursor_pos(self, pos):
        self.cursor_pos = pos

#mengatur masukan keyboard yang digunakan pemain untuk menjawab soal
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

#memeriksa jawaban yang dimasukkan pemain
    def periksa(self):
        if self.ketikan == "":
            return
        if int(self.ketikan) == self.jawaban: #menambahkan jumlah jawaban benar dan memutar efek suara
            self.benar += 1
            self.info = "Benar!"
            if self.sound:
                self.sound.correct_answer()
            if self.benar >= self.target: #jika jumlah jawaban benar sudah mencapai target, mini game dinyatakan selesai dan berhasil
                self.selesai = True
                self.berhasil = True
                return
        else: #Memberikan informasi ketika jawaban pemain salah
            self.info = "Salah! Jawabannya " + str(self.jawaban)
            if self.sound:
                self.sound.wrong_answer()
        self.buat_soal()

#memeriksa apakah waktu permainan sudah habis
    def update(self):
        if not self.selesai and self.sisa_waktu() <= 0:
            self.selesai = True
            self.berhasil = False
            self.timed_out = True

    def gambar(self, layar): #menggambar seluruh elemen visual mini game matematika
        layar.fill((45, 30, 70))
        tengah = self.lebar // 2

        judul = self.font.render("MINI GAME: MATEMATIKA", True, (255, 255, 255)) #menampilkan judul mini game
        layar.blit(judul, (tengah - judul.get_width() // 2, 40))

      #Membuat indikator waktu berupa progress bar
        sisa = self.sisa_waktu()
        panjang = self.lebar - 80
        draw_rect_safe(layar, (90, 70, 110), (40, 100, panjang, 20), border_radius=8)
        isi = int(panjang * sisa / self.durasi)
        if isi > 0:
            warna = (80, 200, 120) if sisa > 10 else (230, 70, 70)
            draw_rect_safe(layar, warna, (40, 100, isi, 20), border_radius=8)

      #menampilkan jumlah waktu yang masih tersedia dalam satuan detik
        t_waktu = self.font.render(f"{int(sisa)} detik", True, (230, 220, 240))
        layar.blit(t_waktu, (tengah - t_waktu.get_width() // 2, 135))

      #menampilkan perkembangan jumlah jawaban benar
        t_benar = self.font.render("Benar: " + str(self.benar) + " / " + str(self.target), True, (255, 200, 120))
        layar.blit(t_benar, (tengah - t_benar.get_width() // 2, 180))

      #menampilkan soal matematika yang harus dijawab
        soal = str(self.a) + " " + self.op + " " + str(self.b) + " = ?"
        t_soal = self.font_besar.render(soal, True, (255, 255, 255))
        layar.blit(t_soal, (tengah - t_soal.get_width() // 2, 260))

      #membuat kotak untuk menampilkan jawaban pemain
        kotak = pygame.Rect(tengah - 110, 360, 220, 70)
        draw_rect_safe(layar, (255, 255, 255), kotak, border_radius=10)
        t_ketik = self.font_besar.render(self.ketikan, True, (45, 30, 70))
        layar.blit(
            t_ketik,
            (kotak.centerx - t_ketik.get_width() // 2, kotak.centery - t_ketik.get_height() // 2),
        )

      #menampilkan informasi mengenai hasil jawaban pemain
        t_info = self.font.render(self.info, True, (255, 220, 120))
        layar.blit(t_info, (tengah - t_info.get_width() // 2, 455))


      #mengatur efek penglihatan ketika blind mode diaktifkan
        if self.blind_mode and self.darkness_mask is not None:
            cx, cy = int(self.cursor_pos[0]), int(self.cursor_pos[1])
            t_now = pygame.time.get_ticks() / 1000.0
            fx = int(math.sin(t_now * 22.0) * 2)
            fy = int(math.cos(t_now * 18.0) * 2)
            layar.blit(self.darkness_mask, (cx + fx - self.lebar, cy + fy - self.tinggi))
            pygame.draw.circle(layar, (150, 75, 220), (cx + fx, cy + fy), 98, width=1)

# 3A) EMBEDDED MINIGAME PAYLOADS & ADAPTER UNIVERSAL (PYGAME + TKINTER)
#menyimpan kode mini game langsung di dalam program BoomSquare
import base64 as _mg_base64
import types as _mg_types
import zlib as _mg_zlib

EMBEDDED_MINIGAME_SOURCES = {
    "tebak_gambar": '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',
    "tebak_brand": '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',
    "memory_normal": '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',
    "memory_nightmare": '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',
}

_EMBEDDED_MINIGAME_CACHE = {}

#mengubah data suara berformat PCM dengan frekuensi 22.050 Hz dan satu saluran audio menjadi objek suara yang dapat diputar oleh Pygame
def _pcm22k_mono_to_sound(raw_pcm_bytes: bytes):
    """Konversi buffer PCM 22050Hz mono ke WAV in-memory agar pitch akurat pada mixer 44100Hz stereo."""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(22050)
        wf.writeframes(raw_pcm_bytes)
    buf.seek(0)
    return pygame.mixer.Sound(file=buf)

#menyesuaikan sistem efek suara pada mini game Pygame
def _patch_pygame_minigame_soundfx(mod):
    """Pastikan SFX 22050Hz mono milik minigame Pygame diputar di pitch normal pada mixer BoomSquare."""
    sfx_cls = getattr(mod, "SoundFX", None)
    if sfx_cls is None or getattr(sfx_cls, "_boomsquare_patched", False):
        return

    for attr_name in ("_make_tone", "_make_shock_sound", "_make_monkey_sound", "_make_lion_roar"):
        orig_fn = getattr(sfx_cls, attr_name, None)
        if orig_fn is None:
            continue

        def _make_wrapper(fn):
            def _wrapped(self, *args, **kwargs):
                orig_sound_cls = pygame.mixer.Sound

                def _sound_proxy(*s_args, **s_kwargs):
                    if "buffer" in s_kwargs and isinstance(s_kwargs["buffer"], (bytes, bytearray)):
                        return _pcm22k_mono_to_sound(bytes(s_kwargs["buffer"]))
                    return orig_sound_cls(*s_args, **s_kwargs)

                pygame.mixer.Sound = _sound_proxy
                try:
                    return fn(self, *args, **kwargs)
                finally:
                    pygame.mixer.Sound = orig_sound_cls

            return _wrapped

        setattr(sfx_cls, attr_name, _make_wrapper(orig_fn))

    sfx_cls._boomsquare_patched = True

#mengambil kode mini game dari EMBEDDED_MINIGAME_SOURCES
def _load_embedded_minigame_module(key: str):
    if key in _EMBEDDED_MINIGAME_CACHE:
        return _EMBEDDED_MINIGAME_CACHE[key]
    raw_source = _mg_zlib.decompress(_mg_base64.b64decode(EMBEDDED_MINIGAME_SOURCES[key])).decode("utf-8")
    mod = _mg_types.ModuleType(f"_boomsquare_mg_{key}")
    mod.__file__ = f"<embedded:{key}>"
    exec(compile(raw_source, mod.__file__, "exec"), mod.__dict__)
    if key in ("tebak_gambar", "tebak_brand"):
        _patch_pygame_minigame_soundfx(mod)
    _EMBEDDED_MINIGAME_CACHE[key] = mod
    return mod

#menentukan apakah mini game berbasis Tkinter berhasil diselesaikan
def _extract_tk_win(payload) -> bool:
    if isinstance(payload, bool):
        return payload
    if isinstance(payload, dict):
        for k in ("victory", "won", "win", "berhasil", "is_win", "cleared"):
            if k in payload:
                return bool(payload[k])
        status = str(payload.get("status", payload.get("result", ""))).lower()
        if status in ("win", "won", "victory", "menang", "clear", "cleared", "success"):
            return True
        if status in ("lose", "lost", "defeat", "kalah", "timeout", "game_over", "failed"):
            return False
        matched = payload.get("matches", payload.get("matched", payload.get("pairs_found")))
        total = payload.get("total_pairs", payload.get("pairs_total", payload.get("total", 10)))
        if isinstance(matched, (int, float)) and isinstance(total, (int, float)) and total > 0:
            return matched >= total
    if isinstance(payload, str):
        return payload.lower() in ("win", "won", "victory", "menang", "clear")
    return False

#menghubungkan antara mini game dengan tampilan utama BoomSquare
class EmbeddedMinigameAdapter:
    """
    Pembungkus agar minigame Pygame (Tebak Gambar / Tebak Brand) dan
    Tkinter (Memory Card Normal / Nightmare) berjalan mulus di dalam loop BoomSquareGUI.
    """

#menyiapkan jenis mini game, judul, tampilan GUI, dan status permainan
    def __init__(self, kind: str, title: str, gui_ref, blind_mode: bool = False):
        self.kind = kind
        self.title = title
        self.gui = gui_ref
        self.blind_mode = blind_mode
        self.selesai = False
        self.berhasil = False
        self.timed_out = False
        self.benar = 0
        self.target = 1
        self._launched = False
        self._frames_drawn = 0
        self._font_title = make_font(22, True)
        self._font_sub = make_font(15, False)

#membuat efek gelap dengan area sorotan di sekitar kursor
    @staticmethod
    def _build_pygame_blind_overlay(w: int, h: int, inner_r: int = 56, outer_r: int = 128):
        surf = pygame.Surface((w * 2, h * 2), pygame.SRCALPHA)
        surf.fill((0, 0, 2, 254))
        cx, cy = w, h
        steps = 42
        for i in range(steps, -1, -1):
            t = i / steps
            r = int(inner_r + (outer_r - inner_r) * t)
            alpha = int(254 * (t ** 1.15))
            pygame.draw.circle(surf, (0, 0, 2, alpha), (cx, cy), r)
        pygame.draw.circle(surf, (0, 0, 0, 0), (cx, cy), inner_r)
        return surf

#menjalankan mini game berbasis Pygame
    def _run_pygame_minigame(self, key: str, cls_name: str):
        mod = _load_embedded_minigame_module(key)
        gui = self.gui
        old_surface = pygame.display.get_surface()
        old_size = old_surface.get_size() if old_surface else gui.windowed_size
        old_caption = pygame.display.get_caption()[0]
        old_flags = pygame.FULLSCREEN if gui.fullscreen else pygame.RESIZABLE
        won = False
        timed_out = False
        correct_count = 0
        total_levels = len(getattr(mod, "LEVELS", [1]))

        orig_pygame_quit = pygame.quit
        gui.sound.pause_music()
        pygame.event.pump()
        try:
            # Cegah panggilan pygame.quit() di dalam minigame agar subsistem utama tetap hidup
            pygame.quit = lambda: None
            game_cls = getattr(mod, cls_name)
            mg = game_cls()
            mg.reset_game()
            mg.state = "PLAYING"
            total_levels = len(getattr(mg, "active_levels", getattr(mod, "LEVELS", [1])))

            if self.blind_mode:
                scr_w, scr_h = mg.screen.get_size()
                blind_mask = self._build_pygame_blind_overlay(scr_w, scr_h, inner_r=56, outer_r=128)
                blind_font = make_font(14, True)
                orig_flip = pygame.display.flip

                def _blind_flip():
                    if getattr(mg, "state", "") == "PLAYING":
                        mx, my = pygame.mouse.get_pos()
                        t_now = pygame.time.get_ticks() / 1000.0
                        fx = int(math.sin(t_now * 22.0) * 2)
                        fy = int(math.cos(t_now * 18.0) * 2)
                        mg.screen.blit(blind_mask, (mx + fx - scr_w, my + fy - scr_h))
                        pygame.draw.circle(mg.screen, (165, 85, 255), (mx + fx, my + fy), 128, width=1)
                    orig_flip()

                pygame.display.flip = _blind_flip

            clock = pygame.time.Clock()
            end_wait = 0.0
            while True:
                dt = min(0.1, clock.tick(60) / 1000.0)
                pygame.event.pump()

                if end_wait > 0.0:
                    pygame.event.clear()
                    mg.draw()
                    end_wait -= dt
                    if end_wait <= 0.0:
                        break
                    continue

                if pygame.event.get(pygame.QUIT):
                    won = False
                    break
                try:
                    mg.handle_events()
                except SystemExit:
                    won = False
                    break

                if mg.state == "MENU":
                    won = False
                    break

                mg.update(dt)
                mg.draw()

                if mg.state == "VICTORY":
                    won = True
                    timed_out = False
                    correct_count = total_levels
                    end_wait = 0.75
                elif mg.state == "GAME_OVER":
                    won = False
                    correct_count = int(getattr(mg, "solved_count", getattr(mg, "level_idx", 0)))
                    reason = str(getattr(mg, "game_over_reason", "")).lower()
                    timed_out = (
                        ("waktu" in reason)
                        or ("time" in reason)
                        or (float(getattr(mg, "time_remaining", 1.0)) <= 0.0)
                    )
                    end_wait = 0.75
        finally:
            if self.blind_mode and "orig_flip" in locals():
                pygame.display.flip = orig_flip
            pygame.quit = orig_pygame_quit
            try:
                pygame.key.set_repeat(0)
            except Exception:
                pass
            pygame.event.pump()
            if not pygame.display.get_init():
                pygame.display.init()
            gui.window = pygame.display.set_mode(old_size, old_flags)
            pygame.display.set_caption(old_caption)
            try:
                pygame.display.set_icon(gui.app_icon_surface)
                apply_pc_window_and_taskbar_icon()
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
            except Exception:
                pass
            pygame.event.clear()
            pygame.event.pump()
            gui.sound.resume_music()

        return won, correct_count, max(1, total_levels), timed_out

#menjalankan mini game Memory Card berbasis Tkinter
    def _run_tkinter_memory(self, key: str, frame_cls_name: str, win_title: str):
        import tkinter as tk

        mod = _load_embedded_minigame_module(key)
        frame_cls = getattr(mod, frame_cls_name)
        gui = self.gui
        outcome = {"won": False, "matched": 0, "total": 10, "timed_out": False}

        was_fullscreen = bool(gui.fullscreen)
        old_surface = pygame.display.get_surface()
        old_size = old_surface.get_size() if old_surface else gui.windowed_size
        old_caption = pygame.display.get_caption()[0]

        gui.sound.pause_music()
        # Jika sedang fullscreen, beralih sementara ke windowed agar jendela Tkinter tidak tertutup
        if was_fullscreen:
            try:
                gui.window = pygame.display.set_mode(gui.windowed_size, pygame.RESIZABLE)
                pygame.display.set_caption(old_caption)
            except Exception:
                pass

        root = tk.Tk()
        root.title(win_title)
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        if sw < 820 or sh < 620:
            root.geometry(f"{sw}x{sh}+0+0")
        else:
            w, h = min(980, int(sw * 0.84)), min(720, int(sh * 0.86))
            root.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")
        min_w = min(700, max(320, sw - 40))
        min_h = min(540, max(380, sh - 60))
        root.minsize(min_w, min_h)
        root.configure(bg="#090204")

        closed = {"flag": False}
        frame_holder = {"frame": None}
        pending_after_ids = []

        def _safe_release_topmost():
            if closed["flag"]:
                return
            try:
                if root.winfo_exists():
                    root.attributes("-topmost", False)
            except Exception:
                pass

        def _safe_close():
            if not closed["flag"]:
                closed["flag"] = True
                for aid in pending_after_ids:
                    try:
                        root.after_cancel(aid)
                    except Exception:
                        pass
                pending_after_ids.clear()
                fr = frame_holder["frame"]
                if fr is not None:
                    fr.running = False
                    if getattr(fr, "loop_id", None):
                        try:
                            fr.after_cancel(fr.loop_id)
                        except Exception:
                            pass
                        fr.loop_id = None
                try:
                    root.quit()
                except Exception:
                    pass
                try:
                    root.destroy()
                except Exception:
                    pass

        def _on_back():
            _safe_close()

        def _on_over(payload=None):
            outcome["won"] = _extract_tk_win(payload)
            if isinstance(payload, dict):
                m = payload.get("matches", payload.get("matched", payload.get("pairs_found")))
                t = payload.get("total_pairs", payload.get("pairs_total", payload.get("total", 10)))
                if isinstance(m, (int, float)):
                    outcome["matched"] = int(m)
                if isinstance(t, (int, float)) and t > 0:
                    outcome["total"] = int(t)
                outcome["timed_out"] = bool(payload.get("timed_out", not outcome["won"]))
            else:
                outcome["timed_out"] = not outcome["won"]
            if outcome["won"]:
                outcome["timed_out"] = False
                if outcome["matched"] == 0:
                    outcome["matched"] = outcome["total"]
            if not closed["flag"]:
                try:
                    pending_after_ids.append(root.after(1500, _safe_close))
                except Exception:
                    _safe_close()

        root.protocol("WM_DELETE_WINDOW", _safe_close)
        frame = frame_cls(root, on_back=_on_back, on_game_over=_on_over)
        frame_holder["frame"] = frame
        frame.pack(fill="both", expand=True)

        # Jika blind_mode aktif pada Memory Card Normal, pasang efek kegelapan + sorot kursor
        if self.blind_mode and key == "memory_normal":
            nightmare_mod = _load_embedded_minigame_module("memory_nightmare")
            draw_dark_fn = getattr(nightmare_mod, "draw_nightmare_darkness", None)
            if draw_dark_fn is not None and hasattr(frame, "board_canvas"):
                ptr_state = {"x": 450.0, "y": 320.0, "active": False}

                def _tk_motion(ev):
                    ptr_state["x"] = float(ev.x)
                    ptr_state["y"] = float(ev.y)
                    ptr_state["active"] = True

                def _tk_leave(_ev):
                    ptr_state["active"] = False

                frame.board_canvas.bind("<Motion>", _tk_motion, add="+")
                frame.board_canvas.bind("<B1-Motion>", _tk_motion, add="+")
                frame.board_canvas.bind("<Enter>", _tk_motion, add="+")
                frame.board_canvas.bind("<Leave>", _tk_leave, add="+")

                orig_after = frame.after

                def _after_with_blind(delay_ms, func=None, *args):
                    if (
                        func is not None
                        and getattr(frame, "running", False)
                        and getattr(func, "__name__", "") == "_anim_loop"
                    ):
                        try:
                            lay = getattr(frame, "layout", {})
                            cw = float(lay.get("w", frame.board_canvas.winfo_width()))
                            ch = float(lay.get("h", frame.board_canvas.winfo_height()))
                            card_w = float(lay.get("card_w", 96.0))
                            core_r = max(52.0, card_w * 0.72)
                            outer_r = max(92.0, card_w * 1.28)
                            draw_dark_fn(
                                frame.board_canvas,
                                int(cw),
                                int(ch),
                                ptr_state["x"],
                                ptr_state["y"],
                                ptr_state["x"],
                                ptr_state["y"],
                                core_r,
                                outer_r,
                                ptr_state["active"],
                                __import__("time").time(),
                            )
                        except Exception:
                            pass
                    return orig_after(delay_ms, func, *args)

                frame.after = _after_with_blind

        def _pump_pygame_while_tk():
            if closed["flag"]:
                return
            try:
                pygame.event.pump()
            except Exception:
                pass
            try:
                if root.winfo_exists():
                    pending_after_ids.append(root.after(80, _pump_pygame_while_tk))
            except Exception:
                pass

        try:
            root.lift()
            try:
                root.attributes("-topmost", True)
                pending_after_ids.append(root.after(250, _safe_release_topmost))
            except Exception:
                pass
            pending_after_ids.append(root.after(80, _pump_pygame_while_tk))
            root.focus_force()
            root.mainloop()
        finally:
            _safe_close()
            try:
                pygame.event.pump()
            except Exception:
                pass
            if was_fullscreen:
                try:
                    gui.window = pygame.display.set_mode(old_size, pygame.FULLSCREEN)
                    pygame.display.set_caption(old_caption)
                    pygame.display.set_icon(gui.app_icon_surface)
                    apply_pc_window_and_taskbar_icon()
                except Exception:
                    pass
            pygame.event.clear()
            try:
                pygame.event.pump()
            except Exception:
                pass
            gui.sound.resume_music()

        return outcome["won"], outcome["matched"], outcome["total"], outcome["timed_out"]

#menangani event, tetapi pada kode ini belum berisi proses khusus (pass)
    def handle_event(self, event):
        pass
      
#menentukan dan menjalankan mini game sesuai jenisnya
    def update(self):
        if self._launched or self.selesai:
            return
        if self._frames_drawn < 1:
            return
        self._launched = True

        if self.kind == "tebak_gambar":
            self.berhasil, self.benar, self.target, self.timed_out = self._run_pygame_minigame(
                "tebak_gambar", "TebakGambarLautan"
            )
        elif self.kind == "tebak_brand":
            self.berhasil, self.benar, self.target, self.timed_out = self._run_pygame_minigame(
                "tebak_brand", "TebakBrandJungle"
            )
        elif self.kind == "memory_normal":
            self.berhasil, self.benar, self.target, self.timed_out = self._run_tkinter_memory(
                "memory_normal", "MemorySatanicNormalFrame", "BoomSquare - Memory Card (Normal)"
            )
        elif self.kind == "memory_nightmare":
            self.berhasil, self.benar, self.target, self.timed_out = self._run_tkinter_memory(
                "memory_nightmare", "MemorySatanicNightmareFrame", "BoomSquare - BOSS NIGHTMARE"
            )

        self.selesai = True

      #menampilkan layar pengantar mini game sebelum dijalankan
    def gambar(self, layar):
        self._frames_drawn += 1
        layar.fill((22, 14, 34))
        cx, cy = LEBAR_PAPAN // 2, TINGGI_LAYAR // 2
        t1 = self._font_title.render(self.title, True, GOLD)
        layar.blit(t1, t1.get_rect(center=(cx, cy)))

# 3B) ABYSSAL OVERLORD BOSS (50 HP, RAGE <= 25 HP, BLINDNESS PEKAT & LEMPAR BATU)
#mengatur karakter boss yang menjadi tantangan pada level terakhir BoomSquare
class Boss:
    def __init__(self, hp_maks=BOSS_MAX_HP, rage_threshold=BOSS_RAGE_THRESHOLD): #mengatur HP maksimum boss, batas HP untuk memasuki fase marah, serta ukuran font
        self.hp_maks = hp_maks
        self.rage_threshold = rage_threshold
        self.font = make_font(15, True)
        self.reset()

#mengembalikan kondisi boss ke keadaan awal
    def reset(self):
        self.hp = self.hp_maks
        self.display_hp = float(self.hp_maks)
        self.enraged = False
        self.rage_triggered_once = False
        self.moves_until_attack = 3
        self.next_attack_type = "BLIND"  # Bergantian antara "BLIND" dan "STONE"
        self.last_mg_milestone = 0
        self.hit_flash = 0.0

#memperbarui tampilan HP boss secara bertahap agar perubahan HP terlihat lebih halus
    def update(self, dt):
        self.display_hp += (self.hp - self.display_hp) * min(1.0, dt * 10.0)
        if self.hit_flash > 0:
            self.hit_flash = max(0.0, self.hit_flash - dt)

#mengurangi HP boss ketika menerima serangan
    def serang(self, jumlah_damage):
        """
        Kurangi HP Boss.
        Setiap 5 HP berkurang (kelipatan 5 HP hilang), Boss memicu minigame acak dengan efek blind.
        Mengembalikan (just_enraged: bool, trigger_boss_mg: bool).
        """
        self.hp = max(0, self.hp - jumlah_damage)
        if jumlah_damage > 0:
            self.hit_flash = 0.35

        just_enraged = False
        if 0 < self.hp <= self.rage_threshold and not self.enraged:
            self.enraged = True
            self.rage_triggered_once = True
            just_enraged = True

        hp_hilang_total = self.hp_maks - self.hp
        milestone_sekarang = hp_hilang_total // 5
        trigger_mg = False
        if self.hp > 0 and milestone_sekarang > self.last_mg_milestone:
            self.last_mg_milestone = milestone_sekarang
            trigger_mg = True

        return just_enraged, trigger_mg

#memeriksa apakah HP boss sudah mencapai nol. Jika iya, fungsi mengembalikan True, yang menandakan boss telah kalah
    def kalah(self):
        return self.hp <= 0

#menampilkan indikator HP boss pada layar permainan
    def gambar(self, layar, x, y, lebar, tinggi):
        draw_rect_safe(layar, (22, 16, 34), (x, y, lebar, tinggi), border_radius=8)
        ratio = max(0.0, self.display_hp / max(1, self.hp_maks))
        isi = int(lebar * ratio)
        if isi > 0:
            bar_col = CRIMSON if self.enraged else (98, 205, 132)
            draw_rect_safe(layar, bar_col, (x, y, isi, tinggi), border_radius=8)

        # Garis penanda batas Fase Marah (25 HP = 50% bar)
        thresh_x = x + int(lebar * (self.rage_threshold / max(1, self.hp_maks)))
        pygame.draw.line(layar, GOLD, (thresh_x, y - 2), (thresh_x, y + tinggi + 2), 2)

        border_col = WHITE if self.hit_flash > 0 else (CRIMSON if self.enraged else (140, 110, 210))
        draw_rect_safe(layar, border_col, (x, y, lebar, tinggi), width=2, border_radius=8)

        status_str = " [MARAH!]" if self.enraged else ""
        teks = self.font.render(f"ABYSSAL BOSS{status_str}  {self.hp} / {self.hp_maks} HP", True, WHITE)
        layar.blit(
            teks,
            (x + lebar // 2 - teks.get_width() // 2,
             y + tinggi // 2 - teks.get_height() // 2),
        )

# 4) SFX MAKHLUK INTERAKTIF
#Membuat class untuk mengelola efek suara tambahan
class ExtraCreatureSFX:
    def __init__(self, sound_manager: SoundManager):
        self.sm = sound_manager #Menerima SoundManager sebagai pengatur audio utama
        self.sounds = {} #Menyimpan suara dalam dictionary self.sounds
        if not sound_manager.audio_ready: #Memeriksa apakah sistem audio siap digunakan, jika belum, proses dihentikan
            return
        try: #membuat enam jenis suara
            self.sounds["pop"] = self._build_wav(self._synth_pop())
            self.sounds["splash"] = self._build_wav(self._synth_splash())
            self.sounds["monkey"] = self._build_wav(self._synth_monkey())
            self.sounds["demon"] = self._build_wav(self._synth_demon())
            self.sounds["golem"] = self._build_wav(self._synth_golem())
            self.sounds["boss_scream"] = self._build_wav(self._synth_boss_scream())
        except Exception:
            self.sounds = {}

#Mengubah kumpulan data suara menjadi format WAV agar dapat diputar menggunakan Pygame
    def _build_wav(self, samples, rate=11025):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            raw = b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)) for s in samples)
            w.writeframes(raw)
        buf.seek(0)
        return pygame.mixer.Sound(buf)

#Menghasilkan suara letupan singkat dengan kombinasi gelombang dan noise
    def _synth_pop(self, rate=11025):
        rnd = random.Random(42)
        n = int(rate * 0.16)
        phase, out = 0.0, []
        for i in range(n):
            t = i / n
            phase += 2 * math.pi * (520 - 320 * t) / rate
            burst = rnd.uniform(-1, 1) * 0.35 * math.exp(-10 * t)
            pop = math.sin(phase) * 0.65 * math.exp(-7 * t)
            out.append((pop + burst) * 0.75)
        return out

#Menghasilkan suara seperti percikan air menggunakan gelombang dan noise acak
    def _synth_splash(self, rate=11025):
        rnd = random.Random(11)
        n = int(rate * 0.22)
        return [
            (math.sin(2 * math.pi * (300 + 500 * (i / n)) * (i / n)) * 0.35 + rnd.uniform(-1, 1) * 0.25)
            * math.exp(-4.5 * (i / n))
            for i in range(n)
        ]

#Menghasilkan suara bernada tinggi dan berubah-ubah menyerupai suara monyet.
    def _synth_monkey(self, rate=11025):
        n = int(rate * 0.42)
        phase, out = 0.0, []
        for i in range(n):
            t = i / n
            freq = 720 + 420 * math.sin(t * 28.0) + 180 * math.sin(t * 9.0)
            phase += 2 * math.pi * freq / rate
            val = math.sin(phase) * 0.65 + (0.25 if math.sin(phase * 2) > 0 else -0.25)
            out.append(val * (math.sin(math.pi * t) ** 0.5) * 0.55)
        return out

#Menghasilkan suara rendah dan kasar menyerupai suara iblis
    def _synth_demon(self, rate=11025):
        rnd = random.Random(666)
        n = int(rate * 0.60)
        phase, out = 0.0, []
        for i in range(n):
            t = i / n
            freq = 135 - 55 * t + 18 * math.sin(t * 45)
            phase += 2 * math.pi * freq / rate
            roar = (0.5 if math.sin(phase) > 0 else -0.5) * 0.55
            fire = rnd.uniform(-1, 1) * (0.45 * min(1.0, t * 4))
            env = math.exp(-1.8 * t) * min(1.0, i / 60)
            out.append((roar + fire) * env * 0.7)
        return out

#Menggabungkan beberapa frekuensi untuk menghasilkan suara berat dan dalam.
    def _synth_golem(self, rate=11025):
        n = int(rate * 0.68)
        p1 = p2 = p3 = 0.0
        out = []
        for i in range(n):
            t = i / n
            p1 += 2 * math.pi * (110 + 30 * math.sin(t * 10)) / rate
            p2 += 2 * math.pi * (220 + 60 * t) / rate
            p3 += 2 * math.pi * (440 + 180 * t) / rate
            s = math.sin(p1) * 0.5 + math.sin(p2) * 0.3 + math.sin(p3) * 0.2
            out.append(s * (math.sin(math.pi * t) ** 0.7) * 0.6)
        return out

#Menggabungkan suara rendah, tinggi, dan noise untuk menghasilkan efek teriakan boss.
    def _synth_boss_scream(self, rate=11025):
        rnd = random.Random(999)
        n = int(rate * 0.58)
        p_roar = p_aura = p_high = 0.0
        out = []
        for i in range(n):
            t = i / n
            freq_roar = 230 - 115 * t + 22 * math.sin(t * 36)
            p_roar += 2 * math.pi * freq_roar / rate
            p_aura += 2 * math.pi * (135 + 45 * math.sin(t * 12)) / rate
            p_high += 2 * math.pi * (480 + 160 * t) / rate
            roar = (0.65 if math.sin(p_roar) >= 0 else -0.65) * 0.42
            aura = math.sin(p_aura) * 0.32 + math.sin(p_high) * 0.16
            grit = rnd.uniform(-1, 1) * 0.18 * (1.0 - 0.5 * t)
            env = math.exp(-1.4 * t) * min(1.0, i / 50.0)
            out.append((roar + aura + grit) * env * 0.72)
        return out

#Memainkan efek suara berdasarkan nama suara yang dipanggil
    def play(self, key: str):
        if self.sm.muted or not self.sm.audio_ready:
            return
        snd = self.sounds.get(key)
        if snd:
            try:
                ch = snd.play()
                if ch:
                    ch.set_volume(self.sm.sfx_volume)
            except Exception:
                pass

# 5) KOMPONEN UI RESPONSIF
#Membuat tombol interaktif yang dapat digunakan pemain untuk menjalankan berbagai fitur dalam game
class UIButton:
    def __init__(self, rect, text="", bg=(255, 105, 150), fg=WHITE, radius=16, icon=None, font_size=22): #Mengatur atribut awal tombol
        self.rect = pygame.Rect(rect)
        self.text = text
        self.bg = bg
        self.fg = fg
        self.radius = radius
        self.icon = icon
        self.font = make_font(font_size, True)
        self.hover = False
        self.pressed = False
        self.anim = 0.0

#Memperbarui kondisi tombol berdasarkan posisi kursor
    def update(self, mouse_pos, dt):
        self.hover = self.rect.collidepoint(mouse_pos)
        target = 1.0 if self.hover else 0.0
        self.anim += (target - self.anim) * min(1.0, 18.0 * dt)

# Mendeteksi interaksi pemain terhadap tombol menggunakan mouse
    def handle_event(self, event, pos):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(pos):
                self.pressed = True
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.pressed = False
        return False

#Menggambar tampilan tombol pada layar permainan.
    def draw(self, surf):
        inflate = int(self.anim * 4) if not self.pressed else -2
        offset_y = 3 if self.pressed else int(-self.anim * 2)
        draw_rect = self.rect.inflate(inflate, inflate).move(0, offset_y)
        shadow_rect = self.rect.inflate(inflate, inflate).move(0, 4)

        draw_rect_safe(surf, tint(self.bg, -55), shadow_rect, border_radius=self.radius)
        fill = tint(self.bg, int(24 * self.anim))
        draw_rect_safe(surf, fill, draw_rect, border_radius=self.radius)
        draw_rect_safe(surf, tint(fill, 48), draw_rect, width=2, border_radius=self.radius)

        cx, cy = draw_rect.center
        if self.icon == "pause":
            bar_w = max(5, draw_rect.w // 6)
            bar_h = int(draw_rect.h * 0.48)
            gap = max(5, draw_rect.w // 7)
            draw_rect_safe(surf, self.fg, (cx - gap // 2 - bar_w, cy - bar_h // 2, bar_w, bar_h), border_radius=3)
            draw_rect_safe(surf, self.fg, (cx + gap // 2, cy - bar_h // 2, bar_w, bar_h), border_radius=3)
        elif self.icon == "back":
            pygame.draw.polygon(surf, self.fg, [(cx - 7, cy), (cx + 5, cy - 8), (cx + 5, cy + 8)])
        elif self.icon == "play" and not self.text:
            pygame.draw.polygon(surf, self.fg, [(cx - 6, cy - 9), (cx - 6, cy + 9), (cx + 10, cy)])
        elif self.icon == "play":
            txt = self.font.render(self.text, True, self.fg)
            sx = cx - (txt.get_width() + 22) // 2
            pygame.draw.polygon(surf, self.fg, [(sx, cy - 8), (sx, cy + 8), (sx + 13, cy)])
            surf.blit(txt, (sx + 22, cy - txt.get_height() // 2))
        elif self.icon == "boss":
            txt = self.font.render(self.text, True, self.fg)
            bx = cx - (txt.get_width() + 26) // 2 + 8
            pygame.draw.circle(surf, self.fg, (bx, cy + 1), 7)
            pygame.draw.polygon(surf, GOLD, [(bx - 6, cy - 4), (bx - 10, cy - 11), (bx - 2, cy - 6)])
            pygame.draw.polygon(surf, GOLD, [(bx + 6, cy - 4), (bx + 10, cy - 11), (bx + 2, cy - 6)])
            surf.blit(txt, (bx + 16, cy - txt.get_height() // 2))
        elif self.icon == "settings":
            txt = self.font.render(self.text, True, self.fg)
            gx = cx - (txt.get_width() + 26) // 2 + 8
            self._draw_gear(surf, gx, cy, 8, self.fg)
            surf.blit(txt, (gx + 18, cy - txt.get_height() // 2))
        elif self.icon == "exit":
            txt = self.font.render(self.text, True, self.fg)
            ex = cx - (txt.get_width() + 24) // 2 + 7
            pygame.draw.circle(surf, self.fg, (ex, cy), 7, 2)
            pygame.draw.line(surf, self.fg, (ex, cy - 9), (ex, cy - 1), 2)
            surf.blit(txt, (ex + 17, cy - txt.get_height() // 2))
        else:
            txt = self.font.render(self.text, True, self.fg)
            surf.blit(txt, txt.get_rect(center=(cx, cy)))

#Menggambar ikon roda pengaturan atau gear
    @staticmethod
    def _draw_gear(surf, cx, cy, r, color):
        pygame.draw.circle(surf, color, (cx, cy), r, 2)
        for i in range(8):
            ang = i * (math.pi / 4)
            pygame.draw.line(
                surf, color,
                (int(cx + math.cos(ang) * (r - 1)), int(cy + math.sin(ang) * (r - 1))),
                (int(cx + math.cos(ang) * (r + 4)), int(cy + math.sin(ang) * (r + 4))),
                2,
            )

#Membuat komponen slider yang dapat digeser oleh pemain untuk mengatur nilai tertentu, misalnya volume suara dan musik
class UISlider:
    def __init__(self, x, y, w, value=0.5, accent=(255, 105, 150)): #Mengatur atribut awal slider
        self.rect = pygame.Rect(x, y, w, 12)
        self.value = max(0.0, min(1.0, value))
        self.accent = accent
        self.dragging = False

#Memeriksa apakah posisi kursor berada di sekitar area slider
    def is_hovered(self, pos):
        return self.rect.inflate(18, 26).collidepoint(pos)

#Mengatur interaksi pemain ketika menggeser slider
    def handle_event(self, event, pos):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.is_hovered(pos):
                self.dragging = True
                self._set_from_x(pos[0])
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._set_from_x(pos[0])
            return True
        return False

#Menghitung nilai slider berdasarkan posisi horizontal kursor
    def _set_from_x(self, mx):
        self.value = max(0.0, min(1.0, (mx - self.rect.x) / self.rect.w))

#Menggambar tampilan slider pada layar
    def draw(self, surf):
        draw_rect_safe(surf, (130, 130, 145), self.rect, border_radius=6)
        fill_w = int(self.rect.w * self.value)
        if fill_w > 0:
            draw_rect_safe(surf, self.accent, (self.rect.x, self.rect.y, fill_w, self.rect.h), border_radius=6)
        kx, ky = self.rect.x + fill_w, self.rect.centery
        pygame.draw.circle(surf, WHITE, (kx, ky), 12 if self.dragging else 10)
        pygame.draw.circle(surf, self.accent, (kx, ky), 7)

# 6) DUNIA INTERAKTIF PER MAP + ABYSSAL OVERLORD BOSS
#Membuat objek dunia interaktif berdasarkan tema dan mode permainan
class InteractiveWorld:
    def __init__(self, theme_name: str, extra_sfx: ExtraCreatureSFX, mode: str = "full", is_boss: bool = False):
        self.theme_name = theme_name
        self.theme = THEMES[theme_name]
        self.sfx = extra_sfx
        self.mode = mode
        self.is_boss = is_boss
        self.t = 0.0
        self.particles = []
        self.waves = []
        self.bubbles = []
        self.shout_timer = 0.0
        self.shout_text = ""
        self.cosmic_aura_timer = 0.0
        self.boss_hurt_timer = 0.0
        self.boss_enraged = False
        self.boss_exploding = False
        self.boss_explode_progress = 0.0
        self.boss_defeated = False
        self.explosion_flash_timer = 0.0
        self.candy_respawn_timer = 0.0
        self.font_shout = make_font(18, True)
        self._init_entities()

#Membuat objek permen pada tema Candy
    def _spawn_candies(self):
        self.candies = []
        y_min = 68 if self.mode == "habitat" else 42
        y_max = 114 if self.mode == "habitat" else TINGGI_LAYAR - 105
        colors = [self.theme["block"], self.theme["block_2"], self.theme["block_3"]]
        count = 7 if self.mode == "habitat" else 14
        for _ in range(count):
            self.candies.append({
                "x": random.uniform(30, LEBAR_PAPAN - 30),
                "y": random.uniform(y_min, y_max),
                "r": random.randint(11, 16) if self.mode == "habitat" else random.randint(13, 21),
                "color": random.choice(colors),
                "phase": random.uniform(0, 6.28),
                "scale": 0.1,
            })

# Membuat objek awal berdasarkan tema yang sedang digunakan
    def _init_entities(self):
        self.candies, self.fishes, self.stars = [], [], []
        y_min = 68 if self.mode == "habitat" else 40
        y_max = 114 if self.mode == "habitat" else TINGGI_LAYAR - 95

        if self.theme_name == "Candy":
            self._spawn_candies()
            for c in self.candies:
                c["scale"] = 1.0
        elif self.theme_name == "Ocean":
            colors = [(255, 145, 90), (255, 215, 80), (65, 150, 220), (70, 205, 190), (255, 110, 155)]
            for _ in range(7 if self.mode == "habitat" else 10):
                self.fishes.append({
                    "x": random.uniform(40, LEBAR_PAPAN - 40),
                    "y": random.uniform(y_min + 6, y_max - 6),
                    "vx": random.choice([-1, 1]) * random.uniform(35, 70),
                    "vy": random.uniform(-12, 12),
                    "size": random.randint(11, 15) if self.mode == "habitat" else random.randint(14, 22),
                    "color": random.choice(colors),
                    "scared": 0.0,
                    "phase": random.uniform(0, 6.28),
                })
        elif self.theme_name == "Galaxy":
            for _ in range(45):
                self.stars.append({
                    "x": random.uniform(0, LEBAR_PAPAN),
                    "y": random.uniform(0, TINGGI_LAYAR),
                    "r": random.uniform(1.0, 2.6),
                    "phase": random.uniform(0, 6.28),
                })

# Menentukan posisi dan skala dasar karakter pada layar
    def _creature_anchor(self):
        if self.is_boss and self.mode == "habitat":
            return (LEBAR_PAPAN - 66, 90, 0.64)
        return (LEBAR_PAPAN // 2, 92, 0.68) if self.mode == "habitat" else (392, 165, 1.0)

# Menentukan posisi kepala karakter monyet
    def _get_monkey_head(self):
        cx, cy, sc = self._creature_anchor()
        sway = math.sin(self.t * 2.1) * (10 * sc)
        shake = math.sin(self.t * 48) * 4 if self.shout_timer > 0 else 0
        return cx + sway + shake, cy - 6 * sc, 20 * sc

# Memeriksa apakah kursor mouse sedang berada di atas objek yang dapat berinteraksi
    def is_hovering_interactive(self, pos):
        if self.is_boss:
            return False
        mx, my = pos
        if self.theme_name == "Candy":
            for c in self.candies:
                cy = c["y"] + math.sin(self.t * 2.2 + c["phase"]) * (4 if self.mode == "habitat" else 6)
                if math.hypot(mx - c["x"], my - cy) <= c["r"] + 6:
                    return True
        elif self.theme_name == "Forest":
            hx, hy, hr = self._get_monkey_head()
            return math.hypot(mx - hx, my - hy) <= hr + 10
        elif self.theme_name in ("Lava", "Galaxy"):
            cx, cy, sc = self._creature_anchor()
            return math.hypot(mx - cx, my - cy) <= 46 * sc
        return False

# Mengatur respons objek ketika pemain melakukan klik mouse
    def handle_click(self, pos):
        if self.is_boss:
            return False
        mx, my = pos
        if self.theme_name == "Candy":
            for idx in range(len(self.candies) - 1, -1, -1):
                c = self.candies[idx]
                cy = c["y"] + math.sin(self.t * 2.2 + c["phase"]) * (4 if self.mode == "habitat" else 6)
                if math.hypot(mx - c["x"], my - cy) <= c["r"] + 6:
                    cx_c, cy_c, r_c, col_c = c["x"], cy, c["r"], c["color"]
                    self.candies.pop(idx)
                    self.sfx.play("pop")

                    self.waves.append({
                        "x": cx_c, "y": cy_c, "r": r_c * 0.5,
                        "max_r": r_c * 3.0, "color": col_c, "life": 0.32,
                    })
                    self.waves.append({
                        "x": cx_c, "y": cy_c, "r": r_c * 0.25,
                        "max_r": r_c * 2.0, "color": WHITE, "life": 0.22,
                    })

                    for _ in range(18):
                        ang = random.uniform(0, 6.28)
                        spd = random.uniform(70, 210)
                        p_col = random.choice([col_c, tint(col_c, 45), WHITE])
                        self.particles.append({
                            "x": cx_c, "y": cy_c,
                            "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                            "life": random.uniform(0.32, 0.55), "max_life": 0.55,
                            "r": random.uniform(2.5, 6.0), "color": p_col,
                            "gravity": 220.0,
                        })

                    if not self.candies:
                        self.candy_respawn_timer = 3.0
                    return True

        elif self.theme_name == "Ocean":
            if self.mode == "full" or (56 <= my <= 126):
                self.sfx.play("splash")
                self.waves.append({"x": mx, "y": my, "r": 8, "max_r": 95, "color": WHITE, "life": 0.55})
                for f in self.fishes:
                    dx, dy = f["x"] - mx, f["y"] - my
                    dist = max(1.0, math.hypot(dx, dy))
                    if dist < 240:
                        f["vx"] = (dx / dist) * 300
                        f["vy"] = (dy / dist) * 300
                        f["scared"] = 0.9
                for _ in range(8):
                    self.bubbles.append({
                        "x": mx + random.uniform(-12, 12), "y": my + random.uniform(-8, 8),
                        "r": random.uniform(2, 5), "vy": random.uniform(-45, -80), "life": 0.9,
                    })
                return True

        elif self.theme_name == "Forest":
            hx, hy, hr = self._get_monkey_head()
            if math.hypot(mx - hx, my - hy) <= hr + 10:
                self.shout_timer = 1.25
                self.shout_text = ""
                self.sfx.play("monkey")
                for i in range(3):
                    self.waves.append({
                        "x": hx, "y": hy, "r": hr + i * 8, "max_r": 95 + i * 18,
                        "color": (255, 245, 140), "life": 0.65,
                    })
                return True

        elif self.theme_name == "Lava":
            cx, cy, sc = self._creature_anchor()
            if math.hypot(mx - cx, my - cy) <= 46 * sc:
                self.shout_timer = 1.35
                self.shout_text = ""
                self.sfx.play("demon")
                self.waves.append({"x": cx, "y": cy, "r": 16, "max_r": 95, "color": (255, 140, 40), "life": 0.5})
                return True

        elif self.theme_name == "Galaxy":
            cx, cy, sc = self._creature_anchor()
            if math.hypot(mx - cx, my - cy) <= 48 * sc:
                self.trigger_cosmic_aura(shout_text="", sfx_key="golem")
                return True
        return False

# Mengaktifkan efek aura kosmik pada karakter
    def trigger_cosmic_aura(self, shout_text: str = "", sfx_key: str = "boss_scream"):
        if self.boss_defeated:
            return
        cx, cy, _ = self._creature_anchor()
        self.shout_timer = 1.35
        self.cosmic_aura_timer = 1.35
        self.boss_hurt_timer = 1.35
        self.shout_text = shout_text
        self.sfx.play(sfx_key)
        for i, col in enumerate([(180, 80, 255), (65, 195, 255), (240, 140, 255)]):
            self.waves.append({
                "x": cx, "y": cy, "r": 14 + i * 10, "max_r": 145 + i * 25,
                "color": col, "life": 0.90,
            })
        for _ in range(26):
            ang = random.uniform(0, 6.28)
            spd = random.uniform(60, 190)
            self.particles.append({
                "x": cx, "y": cy,
                "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                "life": 0.85, "max_life": 0.85, "r": random.randint(2, 5),
                "color": random.choice([(180, 80, 255), (85, 210, 255), (255, 235, 255)]),
            })

# Menjalankan animasi ketika Abyssal Overlord dikalahkan
    def trigger_boss_explosion(self):
        cx, cy, sc = self._creature_anchor()
        self.boss_exploding = False
        self.boss_defeated = True
        self.boss_enraged = False
        self.boss_hurt_timer = 0.0
        self.cosmic_aura_timer = 0.0
        self.shout_timer = 0.0
        self.explosion_flash_timer = 0.45
        self.sfx.play("demon")
        self.sfx.play("pop")

        ring_colors = [WHITE, (255, 235, 110), (255, 95, 50), (255, 65, 155), (165, 85, 255), (85, 225, 255)]
        for i, col in enumerate(ring_colors):
            self.waves.append({
                "x": cx, "y": cy,
                "r": 12 + i * 10,
                "max_r": (210 + i * 38) * max(0.95, sc),
                "color": col,
                "life": 0.95 + i * 0.09,
            })

        burst_colors = [
            WHITE,
            (255, 240, 130),
            (255, 145, 45),
            (255, 65, 135),
            (180, 80, 255),
            (90, 225, 255),
        ]
        for _ in range(96):
            ang = random.uniform(0, 6.28)
            spd = random.uniform(75, 360)
            life = random.uniform(0.65, 1.35)
            self.particles.append({
                "x": cx + random.uniform(-16, 16),
                "y": cy + random.uniform(-14, 14),
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd,
                "life": life,
                "max_life": life,
                "r": random.uniform(3.5, 9.5),
                "color": random.choice(burst_colors),
                "gravity": 135.0,
            })

# Memperbarui seluruh animasi dan pergerakan objek secara berkala
    def update(self, dt, mouse_pos):
        self.t += dt
        if self.shout_timer > 0:
            self.shout_timer = max(0.0, self.shout_timer - dt)
        if self.cosmic_aura_timer > 0:
            self.cosmic_aura_timer = max(0.0, self.cosmic_aura_timer - dt)
        if self.boss_hurt_timer > 0:
            self.boss_hurt_timer = max(0.0, self.boss_hurt_timer - dt)
        if self.explosion_flash_timer > 0:
            self.explosion_flash_timer = max(0.0, self.explosion_flash_timer - dt)

        y_min = 66 if self.mode == "habitat" else 35
        y_max = 116 if self.mode == "habitat" else TINGGI_LAYAR - 95

        if self.theme_name == "Candy":
            if self.candy_respawn_timer > 0:
                self.candy_respawn_timer -= dt
                if self.candy_respawn_timer <= 0:
                    self._spawn_candies()
            for c in self.candies:
                if c["scale"] < 1.0:
                    c["scale"] = min(1.0, c["scale"] + dt * 3.5)

        if self.theme_name == "Ocean" and not self.is_boss:
            mx, my = mouse_pos
            flee_radius = 110 if self.mode == "habitat" else 135
            for f in self.fishes:
                dx, dy = f["x"] - mx, f["y"] - my
                dist = math.hypot(dx, dy)
                if 1.0 < dist < flee_radius:
                    push = (flee_radius - dist) / flee_radius
                    f["vx"] += (dx / dist) * 560 * push * dt
                    f["vy"] += (dy / dist) * 560 * push * dt
                    f["scared"] = max(f["scared"], 0.45)
                    if random.random() < 0.25:
                        self.bubbles.append({
                            "x": f["x"], "y": f["y"], "r": random.uniform(2, 4),
                            "vy": random.uniform(-35, -60), "life": 0.7,
                        })

                speed = math.hypot(f["vx"], f["vy"])
                if speed > 300:
                    f["vx"], f["vy"] = (f["vx"] / speed) * 300, (f["vy"] / speed) * 300
                elif speed > 75:
                    f["vx"] *= (1.0 - 2.2 * dt)
                    f["vy"] *= (1.0 - 2.2 * dt)
                elif speed < 35:
                    f["vx"] += (45 if f["vx"] >= 0 else -45) * dt

                f["x"] += f["vx"] * dt
                f["y"] += f["vy"] * dt
                f["scared"] = max(0.0, f["scared"] - dt)

                if f["x"] < 22:
                    f["x"], f["vx"] = 22, abs(f["vx"])
                elif f["x"] > LEBAR_PAPAN - 22:
                    f["x"], f["vx"] = LEBAR_PAPAN - 22, -abs(f["vx"])
                if f["y"] < y_min:
                    f["y"], f["vy"] = y_min, abs(f["vy"])
                elif f["y"] > y_max:
                    f["y"], f["vy"] = y_max, -abs(f["vy"])

        if self.is_boss and (self.boss_hurt_timer > 0 or self.boss_enraged) and not self.boss_defeated:
            chance = 0.45 if self.boss_hurt_timer > 0 else 0.18
            if random.random() < chance:
                cx, cy, sc = self._creature_anchor()
                ang = random.uniform(0, 6.28)
                spd = random.uniform(45, 130) * sc
                self.particles.append({
                    "x": cx + math.cos(ang) * 14 * sc,
                    "y": cy + math.sin(ang) * 14 * sc,
                    "vx": math.cos(ang) * spd,
                    "vy": math.sin(ang) * spd,
                    "life": 0.45,
                    "max_life": 0.45,
                    "r": random.uniform(2.5, 5.0) * sc,
                    "color": random.choice([(255, 55, 95), (195, 70, 255), (255, 190, 230)]),
                })

        if self.theme_name == "Lava" and not self.is_boss and self.shout_timer > 0.15:
            cx, cy, sc = self._creature_anchor()
            mouth_x, mouth_y = cx - 6 * sc, cy + 6 * sc
            base_ang = math.pi * 0.92 if self.mode == "habitat" else math.pi * 0.80
            for _ in range(4):
                ang = base_ang + random.uniform(-0.28, 0.28)
                spd = random.uniform(170, 310) * sc
                self.particles.append({
                    "x": mouth_x, "y": mouth_y,
                    "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                    "life": 0.42, "max_life": 0.42,
                    "r": random.uniform(5, 11) * sc, "fire": True, "color": (255, 240, 120),
                })

        for p in self.particles[:]:
            p["life"] -= dt
            if p["life"] <= 0:
                self.particles.remove(p)
                continue
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            if p.get("fire"):
                p["vy"] -= 65 * dt
            if p.get("gravity"):
                p["vy"] += p["gravity"] * dt

        for b in self.bubbles[:]:
            b["life"] -= dt
            b["y"] += b["vy"] * dt
            if b["life"] <= 0:
                self.bubbles.remove(b)

        for w in self.waves[:]:
            w["life"] -= dt
            w["r"] += (w["max_r"] - w["r"]) * min(1.0, 8.0 * dt)
            if w["life"] <= 0:
                self.waves.remove(w)

# Menggambar seluruh tampilan dunia interaktif pada layar permainan
    def draw(self, surf):
        bg_col = (34, 12, 26) if (self.is_boss and self.boss_enraged) else self.theme["background"]
        surf.fill(bg_col)
        if self.mode == "habitat":
            habitat_rect = pygame.Rect(14, 52, LEBAR_PAPAN - 28, 72)
            panel_col = (46, 16, 34) if (self.is_boss and self.boss_enraged) else tint(self.theme["empty"], -10 if is_dark(self.theme["background"]) else 8)
            border_col = CRIMSON if (self.is_boss and self.boss_enraged) else self.theme["obstacle"]
            draw_rect_safe(surf, panel_col, habitat_rect, border_radius=14)
            draw_rect_safe(surf, border_col, habitat_rect, width=2, border_radius=14)

        if self.theme_name == "Candy":
            self._draw_candy(surf)
        elif self.theme_name == "Ocean":
            self._draw_ocean(surf)
        elif self.theme_name == "Forest":
            self._draw_forest(surf)
        elif self.theme_name == "Lava":
            self._draw_lava(surf)
        elif self.theme_name == "Galaxy":
            self._draw_galaxy(surf)

        if self.explosion_flash_timer > 0:
            cx, cy, _ = self._creature_anchor()
            frac = self.explosion_flash_timer / 0.45
            flash_r = int(165 * (1.25 - frac * 0.5))
            flash_s = pygame.Surface((flash_r * 2 + 4, flash_r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(flash_s, (255, 245, 190, int(230 * frac)), (flash_r + 2, flash_r + 2), flash_r)
            pygame.draw.circle(flash_s, (255, 120, 70, int(190 * frac)), (flash_r + 2, flash_r + 2), int(flash_r * 0.65))
            surf.blit(flash_s, (int(cx) - flash_r - 2, int(cy) - flash_r - 2))

        if self.cosmic_aura_timer > 0 and self.theme_name != "Galaxy" and not self.boss_defeated:
            cx, cy, sc = self._creature_anchor()
            aura_r = int((46 + 6 * math.sin(self.t * 9)) * sc)
            aura_s = pygame.Surface((aura_r * 2 + 4, aura_r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(aura_s, (170, 90, 255, 135), (aura_r + 2, aura_r + 2), aura_r)
            pygame.draw.circle(aura_s, (80, 210, 255, 180), (aura_r + 2, aura_r + 2), int(aura_r * 0.72), 3)
            surf.blit(aura_s, (int(cx) - aura_r - 2, int(cy) - aura_r - 2))

        for w in self.waves:
            alpha = int(max(0, min(255, w["life"] * 420)))
            r = int(w["r"])
            if r > 2:
                s = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(s, (*w["color"], alpha), (r + 2, r + 2), r, 3)
                surf.blit(s, (int(w["x"] - r - 2), int(w["y"] - r - 2)))

        for p in self.particles:
            ratio = max(0.0, p["life"] / p["max_life"])
            if p.get("fire"):
                col = (255, 245, 130) if ratio > 0.65 else ((255, 135, 35) if ratio > 0.35 else (210, 45, 25))
                rad = max(2, int(p["r"] * (0.4 + ratio * 0.8)))
            else:
                col = p["color"]
                rad = max(1, int(p["r"] * ratio))
            pygame.draw.circle(surf, col, (int(p["x"]), int(p["y"])), rad)

        if self.shout_timer > 0 and self.shout_text and self.mode != "habitat" and not self.boss_defeated:
            cx, cy, sc = self._creature_anchor()
            bx = int(cx - 58 * sc)
            by = int(cy - 44 * sc)
            txt = self.font_shout.render(self.shout_text, True, BLACK)
            box = txt.get_rect(center=(bx, by)).inflate(16, 10)
            box.clamp_ip(pygame.Rect(10, 54, LEBAR_PAPAN - 20, TINGGI_LAYAR - 64))
            draw_rect_safe(surf, WHITE, box, border_radius=10)
            border_col = (180, 80, 255) if self.cosmic_aura_timer > 0 else self.theme["block"]
            draw_rect_safe(surf, border_col, box, width=2, border_radius=10)
            surf.blit(txt, txt.get_rect(center=box.center))

# Menggambar permen berbentuk lingkaran dengan warna yang bervariasi, permen memiliki gerakan naik-turun dan efek kilauan berwarna putih
    def _draw_candy(self, surf):
        amp = 4 if self.mode == "habitat" else 6
        for c in self.candies:
            cy = c["y"] + math.sin(self.t * 2.2 + c["phase"]) * amp
            r = max(2, int(c["r"] * c["scale"]))
            pygame.draw.circle(surf, c["color"], (int(c["x"]), int(cy)), r)
            pygame.draw.circle(surf, WHITE, (int(c["x"] - r * 0.3), int(cy - r * 0.3)), max(2, r // 4))
            pygame.draw.arc(
                surf, WHITE,
                pygame.Rect(int(c["x"] - r * 0.65), int(cy - r * 0.65), int(r * 1.3), int(r * 1.3)),
                0.4, 2.2, 2,
            )

# Menggambar ikan dan gelembung air. Bentuk ikan dibuat menggunakan kombinasi poligon, elips, dan lingkaran. Arah ikan juga disesuaikan dengan arah geraknya
    def _draw_ocean(self, surf):
        for b in self.bubbles:
            pygame.draw.circle(surf, WHITE, (int(b["x"]), int(b["y"])), max(1, int(b["r"])), 1)
        for f in self.fishes:
            x, y, sz = int(f["x"]), int(f["y"]), int(f["size"])
            facing = 1 if f["vx"] >= 0 else -1
            wag = int(math.sin(self.t * (22 if f["scared"] > 0 else 9) + f["phase"]) * 4)
            tail = [
                (x - facing * sz, y),
                (x - facing * int(sz * 1.65), int(y - sz * 0.55) + wag),
                (x - facing * int(sz * 1.65), int(y + sz * 0.55) + wag),
            ]
            pygame.draw.polygon(surf, tint(f["color"], -25), tail)
            pygame.draw.ellipse(surf, f["color"], pygame.Rect(x - sz, y - int(sz * 0.58), sz * 2, int(sz * 1.16)))
            ex, ey = x + facing * int(sz * 0.45), y - int(sz * 0.12)
            eye_r = 4 if f["scared"] > 0 else 3
            pygame.draw.circle(surf, WHITE, (ex, ey), eye_r)
            pygame.draw.circle(surf, BLACK, (ex + facing, ey), max(1, eye_r - 2))

# Menggambar karakter monyet dengan bagian tubuh, kepala, telinga, mata, dan mulut. Bentuk karakter dibuat menggunakan lingkaran, elips, dan garis
    def _draw_forest(self, surf):
        cx, cy, sc = self._creature_anchor()
        hx, hy, hr = self._get_monkey_head()
        top_y = 56 if self.mode == "habitat" else 0
        pygame.draw.line(surf, (70, 125, 60), (int(cx), top_y), (int(hx), int(hy - hr * 0.9)), 4)
        pygame.draw.line(surf, (130, 82, 48), (int(hx - 14 * sc), int(hy + 12 * sc)), (int(hx), int(hy - hr * 1.1)), 5)
        pygame.draw.line(surf, (130, 82, 48), (int(hx + 14 * sc), int(hy + 12 * sc)), (int(hx), int(hy - hr * 1.1)), 5)

        body = pygame.Rect(int(hx - 16 * sc), int(hy + 10 * sc), int(32 * sc), int(28 * sc))
        pygame.draw.ellipse(surf, (135, 85, 50), body)
        pygame.draw.ellipse(surf, (220, 180, 140), body.inflate(int(-10 * sc), int(-8 * sc)))

        ear_r = max(3, int(8 * sc))
        for sign in (-1, 1):
            pygame.draw.circle(surf, (135, 85, 50), (int(hx + sign * hr), int(hy - 2 * sc)), ear_r)
            pygame.draw.circle(surf, (230, 185, 145), (int(hx + sign * hr), int(hy - 2 * sc)), max(2, ear_r - 3))

        pygame.draw.circle(surf, (145, 92, 55), (int(hx), int(hy)), int(hr))
        pygame.draw.ellipse(
            surf, (235, 195, 155),
            pygame.Rect(int(hx - hr * 0.72), int(hy - hr * 0.35), int(hr * 1.44), int(hr * 1.15)),
        )
        pygame.draw.circle(surf, BLACK, (int(hx - 6 * sc), int(hy - 4 * sc)), max(2, int(3 * sc)))
        pygame.draw.circle(surf, BLACK, (int(hx + 6 * sc), int(hy - 4 * sc)), max(2, int(3 * sc)))

        if self.shout_timer > 0:
            pygame.draw.ellipse(
                surf, (190, 35, 45),
                pygame.Rect(int(hx - 8 * sc), int(hy + 3 * sc), int(16 * sc), int(13 * sc)),
            )
        else:
            pygame.draw.arc(
                surf, (90, 45, 30),
                pygame.Rect(int(hx - 7 * sc), int(hy + 2 * sc), int(14 * sc), int(9 * sc)),
                3.3, 6.1, 2,
            )

# Menggambar singgasana karakter pada tema Lava, bagian singgasana dibuat menggunakan persegi panjang dan poligon, dilengkapi warna gelap serta cahaya menyerupai lava
    def _draw_lava_throne(self, surf, cx, cy, sc):
        tx = int(cx)
        ty = int(cy + 14 * sc)
        glow_pulse = 0.75 + 0.25 * math.sin(self.t * (10 if self.shout_timer > 0 else 4))
        lava_glow = (
            min(255, int(255 * glow_pulse)),
            min(255, int((155 if self.shout_timer > 0 else 105) * glow_pulse)),
            30,
        )
        obsidian_dark = (26, 16, 22)
        obsidian_mid = (42, 24, 30)
        obsidian_edge = (95, 42, 36)

        step_bot = pygame.Rect(int(tx - 64 * sc), int(ty + 20 * sc), int(128 * sc), max(4, int(11 * sc)))
        step_top = pygame.Rect(int(tx - 52 * sc), int(ty + 11 * sc), int(104 * sc), max(4, int(10 * sc)))
        draw_rect_safe(surf, obsidian_dark, step_bot, border_radius=4)
        draw_rect_safe(surf, obsidian_edge, step_bot, width=1, border_radius=4)
        draw_rect_safe(surf, obsidian_mid, step_top, border_radius=4)
        draw_rect_safe(surf, obsidian_edge, step_top, width=1, border_radius=4)

        pygame.draw.line(
            surf, lava_glow,
            (int(tx - 44 * sc), int(ty + 21 * sc)),
            (int(tx + 44 * sc), int(ty + 21 * sc)),
            max(1, int(2 * sc)),
        )

        back_pts = [
            (int(tx - 38 * sc), int(ty + 12 * sc)),
            (int(tx - 44 * sc), int(ty - 42 * sc)),
            (int(tx - 30 * sc), int(ty - 32 * sc)),
            (int(tx - 20 * sc), int(ty - 62 * sc)),
            (int(tx - 9 * sc), int(ty - 46 * sc)),
            (tx, int(ty - 72 * sc)),
            (int(tx + 9 * sc), int(ty - 46 * sc)),
            (int(tx + 20 * sc), int(ty - 62 * sc)),
            (int(tx + 30 * sc), int(ty - 32 * sc)),
            (int(tx + 44 * sc), int(ty - 42 * sc)),
            (int(tx + 38 * sc), int(ty + 12 * sc)),
        ]
        pygame.draw.polygon(surf, obsidian_dark, back_pts)
        pygame.draw.polygon(surf, obsidian_edge, back_pts, max(1, int(2 * sc)))

        inner_pts = [
            (int(tx - 26 * sc), int(ty + 8 * sc)),
            (int(tx - 28 * sc), int(ty - 28 * sc)),
            (tx, int(ty - 50 * sc)),
            (int(tx + 28 * sc), int(ty - 28 * sc)),
            (int(tx + 26 * sc), int(ty + 8 * sc)),
        ]
        pygame.draw.polygon(surf, obsidian_mid, inner_pts)
        rune_pts = [
            (tx, int(ty - 40 * sc)),
            (int(tx + 10 * sc), int(ty - 26 * sc)),
            (tx, int(ty - 12 * sc)),
            (int(tx - 10 * sc), int(ty - 26 * sc)),
        ]
        pygame.draw.polygon(surf, lava_glow, rune_pts)

        seat_rect = pygame.Rect(int(tx - 36 * sc), int(ty + 2 * sc), int(72 * sc), max(4, int(11 * sc)))
        draw_rect_safe(surf, (130, 34, 28), seat_rect, border_radius=3)
        draw_rect_safe(surf, (220, 95, 45), seat_rect, width=1, border_radius=3)

        for sign in (-1, 1):
            arm_x = int(tx + sign * 38 * sc - (7 * sc))
            arm_rect = pygame.Rect(arm_x, int(ty - 14 * sc), max(5, int(14 * sc)), max(6, int(26 * sc)))
            draw_rect_safe(surf, obsidian_mid, arm_rect, border_radius=4)
            draw_rect_safe(surf, obsidian_edge, arm_rect, width=1, border_radius=4)

            torch_x = int(tx + sign * 38 * sc)
            torch_y = int(ty - 17 * sc)
            flicker = math.sin(self.t * 18 + sign) * (2.5 * sc)
            flame_pts = [
                (int(torch_x - 5 * sc), torch_y),
                (int(torch_x + flicker), int(torch_y - 12 * sc)),
                (int(torch_x + 5 * sc), torch_y),
            ]
            pygame.draw.polygon(surf, (255, 110, 30), flame_pts)
            pygame.draw.circle(surf, (255, 230, 110), (torch_x, int(torch_y - 3 * sc)), max(1, int(3 * sc)))

# Menggambar karakter iblis pada tema Lava. karakter dilengkapi sayap, tanduk, mata, dan mulut, gerakan tubuh serta sayap dibuat menggunakan fungsi sinus sehingga terlihat bergerak
    def _draw_lava(self, surf):
        cx, cy, sc = self._creature_anchor()
        prev_clip = surf.get_clip()
        if self.mode == "habitat":
            surf.set_clip(pygame.Rect(16, 54, LEBAR_PAPAN - 32, 68))

        self._draw_lava_throne(surf, cx, cy, sc)

        bob = math.sin(self.t * 3.0) * (3.5 * sc)
        shake = math.sin(self.t * 50) * 3 if self.shout_timer > 0 else 0
        dx, dy = int(cx + shake), int(cy + 2 * sc + bob)
        flap = math.sin(self.t * (16 if self.shout_timer > 0 else 5)) * (8 * sc)

        for sign in (-1, 1):
            wing = [
                (int(dx + sign * 16 * sc), dy),
                (int(dx + sign * 46 * sc), int(dy - 18 * sc + flap)),
                (int(dx + sign * 34 * sc), int(dy + 14 * sc)),
            ]
            pygame.draw.polygon(surf, (140, 30, 25), wing)
            horn = [
                (int(dx + sign * 14 * sc), int(dy - 16 * sc)),
                (int(dx + sign * 24 * sc), int(dy - 38 * sc)),
                (int(dx + sign * 4 * sc), int(dy - 20 * sc)),
            ]
            pygame.draw.polygon(surf, (255, 195, 70), horn)

        pygame.draw.circle(surf, (245, 65, 35) if self.shout_timer > 0 else (200, 45, 35), (dx, dy), int(24 * sc))
        eye_col = (255, 255, 160) if self.shout_timer > 0 else (255, 200, 50)
        for sign in (-1, 1):
            pygame.draw.polygon(
                surf, eye_col,
                [
                    (int(dx + sign * 12 * sc), int(dy - 8 * sc)),
                    (int(dx + sign * 4 * sc), int(dy - 3 * sc)),
                    (int(dx + sign * 11 * sc), int(dy - 1 * sc)),
                ],
            )

        if self.shout_timer > 0:
            pygame.draw.ellipse(
                surf, (255, 235, 110),
                pygame.Rect(int(dx - 11 * sc), int(dy + 3 * sc), int(22 * sc), int(14 * sc)),
            )
        else:
            pygame.draw.line(surf, (60, 15, 15), (int(dx - 9 * sc), int(dy + 9 * sc)), (int(dx + 9 * sc), int(dy + 9 * sc)), 3)

        if self.mode == "habitat":
            surf.set_clip(prev_clip)

# Menggambar bintang dan karakter Abyssal Overlord pada tema Galaxy
    def _draw_galaxy(self, surf):
        for st in self.stars:
            if self.mode == "habitat" and not (54 <= st["y"] <= 122):
                continue
            glow = 160 + int(95 * math.sin(self.t * 3 + st["phase"]))
            pygame.draw.circle(surf, (glow, glow, 255), (int(st["x"]), int(st["y"])), max(1, int(st["r"])))

        if self.is_boss and self.boss_defeated:
            return

        cx, cy, base_sc = self._creature_anchor()
        exploding = self.is_boss and self.boss_exploding
        prog = self.boss_explode_progress if exploding else 0.0
        sc = base_sc * (1.0 + 0.36 * prog) if exploding else base_sc

        hurt_react = (self.boss_hurt_timer > 0) if self.is_boss else (self.shout_timer > 0)
        enraged = self.boss_enraged

        if exploding:
            shake = math.sin(self.t * 105) * (8.5 + 7.0 * prog)
            bob = 0
        elif hurt_react:
            shake = math.sin(self.t * 58) * 4.5
            bob = math.sin(self.t * 4.5) * (5 * sc)
        elif self.is_boss and enraged:
            shake = math.sin(self.t * 24) * 1.5
            bob = math.sin(self.t * 6.0) * (3.5 * sc)
        elif self.is_boss:
            shake = 0
            bob = math.sin(self.t * 2.8) * (2.5 * sc)
        else:
            shake = 0
            bob = math.sin(self.t * 2.5) * (6 * sc)

        gx, gy = int(cx + shake), int(cy + bob)

        if exploding or hurt_react or enraged or not self.is_boss:
            aura_base = (58 + int(24 * prog)) if exploding else (52 if (hurt_react or enraged) else 38)
            aura_r = int((aura_base + 5 * math.sin(self.t * 9)) * sc)
            aura_s = pygame.Surface((aura_r * 2 + 4, aura_r * 2 + 4), pygame.SRCALPHA)
            alpha = 230 if exploding else (165 if hurt_react else (115 if enraged else 65))
            outer_col = (255, 220, 120, alpha) if exploding else ((225, 45, 95, alpha) if enraged else (170, 90, 255, alpha))
            inner_col = (255, 110, 80, min(255, alpha + 25)) if exploding else ((255, 175, 70, min(255, alpha + 25)) if enraged else (80, 210, 255, min(255, alpha + 30)))
            pygame.draw.circle(aura_s, outer_col, (aura_r + 2, aura_r + 2), aura_r)
            pygame.draw.circle(aura_s, inner_col, (aura_r + 2, aura_r + 2), int(aura_r * 0.72), 3)
            surf.blit(aura_s, (gx - aura_r - 2, gy - aura_r - 2))

        # Tanduk Abyssal Overlord saat mode Boss
        if self.is_boss:
            horn_col = (255, 105, 75) if enraged else (185, 155, 235)
            pygame.draw.polygon(surf, horn_col, [(int(gx - 18 * sc), int(gy - 14 * sc)), (int(gx - 32 * sc), int(gy - 36 * sc)), (int(gx - 8 * sc), int(gy - 22 * sc))])
            pygame.draw.polygon(surf, horn_col, [(int(gx + 18 * sc), int(gy - 14 * sc)), (int(gx + 32 * sc), int(gy - 36 * sc)), (int(gx + 8 * sc), int(gy - 22 * sc))])

        if exploding or hurt_react or enraged:
            orb_count = 8 if exploding else 6
            orb_spd = 9.5 if exploding else (6.5 if enraged else 5.2)
            orb_col = (255, 235, 140) if exploding else ((255, 90, 130) if enraged else (110, 230, 255))
            for i in range(orb_count):
                ang = self.t * orb_spd + i * (2 * math.pi / orb_count)
                pygame.draw.circle(
                    surf, orb_col,
                    (int(gx + math.cos(ang) * 42 * sc), int(gy + math.sin(ang) * 42 * sc)),
                    max(2, int(3.5 * sc)),
                )

        fist_bob = int(math.sin(self.t * 6) * 5 * sc)
        fist_y = gy + fist_bob
        flash_white = exploding and ((pygame.time.get_ticks() // 50) % 2 == 0)
        fist_col = WHITE if flash_white else ((255, 130, 70) if exploding else ((155, 38, 78) if enraged else (95, 80, 145)))
        draw_rect_safe(surf, fist_col, pygame.Rect(int(gx - 42 * sc), int(fist_y - 8 * sc), int(14 * sc), int(16 * sc)), border_radius=4)
        draw_rect_safe(surf, fist_col, pygame.Rect(int(gx + 28 * sc), int(fist_y - 8 * sc), int(14 * sc), int(16 * sc)), border_radius=4)

        pts = [
            (gx, int(gy - 28 * sc)),
            (int(gx + 22 * sc), int(gy - 8 * sc)),
            (int(gx + 16 * sc), int(gy + 24 * sc)),
            (int(gx - 16 * sc), int(gy + 24 * sc)),
            (int(gx - 22 * sc), int(gy - 8 * sc)),
        ]
        if flash_white:
            body_col, edge_col = WHITE, (255, 225, 110)
        elif exploding:
            body_col, edge_col = (245, 95, 65), (255, 240, 160)
        elif enraged:
            body_col, edge_col = (145, 35, 85), (255, 85, 145)
        else:
            body_col, edge_col = (85, 65, 130), (185, 120, 255)
        pygame.draw.polygon(surf, body_col, pts)
        pygame.draw.polygon(surf, edge_col, pts, 2)

        core = WHITE if exploding else ((255, 210, 75) if enraged else (WHITE if hurt_react else (90, 220, 255)))
        pygame.draw.polygon(
            surf, core,
            [
                (gx, int(gy - 4 * sc)),
                (int(gx + 7 * sc), int(gy + 6 * sc)),
                (gx, int(gy + 16 * sc)),
                (int(gx - 7 * sc), int(gy + 6 * sc)),
            ],
        )
        if enraged:
            pygame.draw.polygon(surf, core, [(int(gx - 13 * sc), int(gy - 15 * sc)), (int(gx - 3 * sc), int(gy - 10 * sc)), (int(gx - 11 * sc), int(gy - 8 * sc))])
            pygame.draw.polygon(surf, core, [(int(gx + 13 * sc), int(gy - 15 * sc)), (int(gx + 3 * sc), int(gy - 10 * sc)), (int(gx + 11 * sc), int(gy - 8 * sc))])
        else:
            draw_rect_safe(surf, core, pygame.Rect(int(gx - 10 * sc), int(gy - 14 * sc), int(20 * sc), max(3, int(5 * sc))), border_radius=2)

# 7) APLIKASI UTAMA GUI BOOMSQUARE: ABYSSAL BOSS EDITION
# bagian utama yang mengatur tampilan antarmuka (GUI), alur permainan, level, mini game, suara, hingga pertarungan Boss
class BoomSquareGUI:
    def __init__(self): # mempersiapkan seluruh kebutuhan awal permainan
        pygame.init()
        pygame.font.init()
        pygame.display.init()

        self.app_icon_surface = create_boomsquare_logo_surface(64, rounded=False)
        self.home_logo_surface = create_boomsquare_logo_surface(164, rounded=True)
        self.header_logo_surface = create_boomsquare_logo_surface(34, rounded=True)
        try:
            pygame.display.set_icon(self.app_icon_surface)
        except Exception:
            pass

        init_w, init_h = self._compute_initial_window_size()
        self.fullscreen = False
        self.windowed_size = (init_w, init_h)
        self.window = pygame.display.set_mode((init_w, init_h), pygame.RESIZABLE)
        pygame.display.set_caption(TITLE)
        apply_pc_window_and_taskbar_icon()

        self.canvas = pygame.Surface((LEBAR_PAPAN, TINGGI_LAYAR), 0, 32)
        self.clock = pygame.time.Clock()
        self.running = True
        self._cursor_hand = False
        self.click_ripples = []

        self._show_loading_frame()

        self.sound = SoundManager()
        self.extra_sfx = ExtraCreatureSFX(self.sound)
        self.sound.background_music()

        self.font_title = make_font(48, True)
        self.font_h1 = make_font(28, True)
        self.font_h2 = make_font(18, True)
        self.font_sm = make_font(14, True)
        self.font_xs = make_font(12, False)

        # Pre-render masker kegelapan Eclipse Blindness (Normal & Enraged) dengan lubang senter kursor
        self.darkness_normal = self._build_darkness_surface(
            BLIND_ALPHA_NORMAL, LIGHT_RADIUS_NORMAL, LIGHT_CORE_NORMAL
        )
        self.darkness_enraged = self._build_darkness_surface(
            BLIND_ALPHA_ENRAGED, LIGHT_RADIUS_ENRAGED, LIGHT_CORE_ENRAGED
        )

        # State: "HOME", "LEVEL_SELECT", "PLAY", "MINIGAME"
        # Overlay: None, "SETTINGS", "PAUSE", "LEVEL_CLEAR", "GAME_OVER", "MINIGAME_RESULT", "DEV_MODE"
        self.state = "HOME"
        self.overlay = None
        self.current_level = 1
        self.max_unlocked_level = 1
        self.completed_maps = set()
        self.level_stars = {}
        self.last_level_stars = 0
        self.unlocked_bgs = {DEFAULT_THEME}
        self.home_bg_theme = DEFAULT_THEME

        # Muat kemajuan dari data/save.json (bila ada) dan skor tertinggi dari data/highscore.txt
        self.highscore = data_manager.muat_highscore()
        self.muat_progres()

        # Progres & papan permainan
        self.total_score = 0
        self.level_score = 0
        self.level_target = LEVEL_TARGETS[1]
        self.moves_max = LEVEL_MOVES[1]
        self.moves_left = self.moves_max
        self.combo = 0
        self.game_over_reason = ""
        self.board = [[0 for _ in range(JUMLAH)] for _ in range(JUMLAH)]
        self.gems = set()
        self.permata_terkumpul = 0
        self.tray = [None, None, None]
        self.selected_slot = 0
        self.dragging_slot = None
        self.drag_pos = (0, 0)
        self.board_particles = []
        self.score_popups = []

        # Minigame pergantian map & minigame skill Boss
        self.active_minigame = None
        self.pending_transition = None
        self.last_minigame_won = False
        self.last_minigame_correct = 0
        self.last_minigame_target = 0
        self.last_minigame_kind = "matematika"
        self.last_boss_mg_kind = None
        self.minigame_source = "transition"

        # Boss State (50 HP, Marah saat HP <= 25, Eclipse Blindness & Lempar Batu)
        self.boss = Boss(hp_maks=BOSS_MAX_HP, rage_threshold=BOSS_RAGE_THRESHOLD)
        self.boss_active = False
        self.boss_aura_queue = 0
        self.boss_aura_cooldown = 0.0
        self.boss_crystal_moves = 0
        self.boss_defeat_timer = 0.0
        self.boss_exploded_done = False
        self.boss_spark_accum = 0.0
        self.blind_turns_left = 0
        self.blind_timer = 0.0
        self.blind_alpha_mult = 0.0
        self.shake_timer = 0.0
        self.shake_intensity = 0
        self.pesan_boss = ""
        self.pesan_sampai = 0

        # Mode Developer tersembunyi (kode: 161226)
        self.dev_code_buffer = ""
        self.dev_unlocked = False
        self.god_mode = False

        self.toast_text = ""
        self.toast_timer = 0.0

        self.home_world = InteractiveWorld(self.home_bg_theme, self.extra_sfx, mode="full", is_boss=False)
        self.play_world = InteractiveWorld(self._active_play_theme(), self.extra_sfx, mode="habitat", is_boss=False)
        self._build_ui()

# membuat efek kegelapan dengan ukuran dua kali area papan permainan
    @staticmethod
    def _build_darkness_surface(max_alpha, outer_r, inner_r):
        """
        Membuat permukaan kegelapan berukuran 2x layar dengan lubang senter radial
        halus di tengah agar kursor berfungsi sebagai lampu senter di kegelapan pekat.
        """
        w, h = LEBAR_PAPAN * 2, TINGGI_LAYAR * 2
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        surf.fill((0, 0, 2, max_alpha))

        cx, cy = w // 2, h // 2
        steps = 44
        for i in range(steps, -1, -1):
            t = i / steps
            r = int(inner_r + (outer_r - inner_r) * t)
            falloff = t ** 1.15
            alpha = int(max_alpha * falloff)
            pygame.draw.circle(surf, (0, 0, 2, alpha), (cx, cy), r)

        pygame.draw.circle(surf, (0, 0, 0, 0), (cx, cy), inner_r)
        return surf

# menentukan ukuran awal jendela aplikasi berdasarkan resolusi layar perangkat
    @staticmethod
    def _compute_initial_window_size():
        try:
            info = pygame.display.Info()
            if info.current_w > 0 and info.current_h > 0:
                max_h = max(480, int(info.current_h * 0.85))
                max_w = max(360, int(info.current_w * 0.90))
                scale = min(1.0, max_h / TINGGI_LAYAR, max_w / LEBAR_PAPAN)
                return max(340, int(LEBAR_PAPAN * scale)), max(480, int(TINGGI_LAYAR * scale))
        except Exception:
            pass
        return LEBAR_PAPAN, TINGGI_LAYAR

# menampilkan layar pemuatan sebelum permainan dimulai
    def _show_loading_frame(self):
        self.window.fill(WARNA_BG)
        cx, cy = self.window.get_rect().center
        logo_load = create_boomsquare_logo_surface(120, rounded=True)
        self.window.blit(logo_load, logo_load.get_rect(center=(cx, cy - 58)))
        f = make_font(26, True)
        t = f.render("Memuat BoomSquare...", True, WARNA_TEKS)
        self.window.blit(t, t.get_rect(center=(cx, cy + 36)))
        pygame.display.flip()
        pygame.event.pump()

# menghitung skala tampilan permainan berdasarkan ukuran jendela
    def _viewport(self):
        self.window = pygame.display.get_surface() or self.window
        win_w, win_h = self.window.get_size()
        scale = max(0.2, min(win_w / LEBAR_PAPAN, win_h / TINGGI_LAYAR))
        sw = max(1, int(LEBAR_PAPAN * scale))
        sh = max(1, int(TINGGI_LAYAR * scale))
        ox = (win_w - sw) // 2
        oy = (win_h - sh) // 2
        return scale, ox, oy, sw, sh

# mengubah posisi kursor dari koordinat jendela menjadi koordinat logis permainan
    def to_logical(self, win_pos):
        scale, ox, oy, _, _ = self._viewport()
        return (int((win_pos[0] - ox) / scale), int((win_pos[1] - oy) / scale))

# mengubah bentuk kursor menjadi tangan atau panah
    def _set_cursor(self, hand: bool):
        if hand == self._cursor_hand:
            return
        self._cursor_hand = hand
        try:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hand else pygame.SYSTEM_CURSOR_ARROW)
        except Exception:
            pass
# mengaktifkan atau menonaktifkan mode layar penuh
    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.windowed_size = self.window.get_size()
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.window = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        apply_pc_window_and_taskbar_icon()

# menentukan tema permainan berdasarkan level yang sedang dimainkan dengan memanggil get_theme_for_level(self.current_level)
    def _active_play_theme(self) -> str:
        return get_theme_for_level(self.current_level)

# LOGIKA BALOK DRAG & DROP & INTERAKSI BOSS
# menentukan posisi awal papan permainan dan ukuran setiap kotak
    @staticmethod
    def _board_metrics():
        cell = 46
        return (LEBAR_PAPAN - cell * JUMLAH) // 2, 134, cell
      
# menentukan posisi dan ukuran area slot balok berdasarkan indeks slot
    @staticmethod
    def _tray_slot_rect(idx: int):
        tray_y = 514
        return pygame.Rect(idx * LEBAR_SLOT + 8, tray_y + 12, LEBAR_SLOT - 16, 138)

# membuat objek balok dengan bentuk dan warna tertentu
    @staticmethod
    def _make_piece(cells=None, color_idx=None, bom=False):
        if bom:
            return {
                "cells": [(0, 0)],
                "w": 1,
                "h": 1,
                "color_idx": 1,
                "bom": True,
            }
        shape = list(random.choice(BLOCK_SHAPES) if cells is None else cells)
        w = max(dx for dx, _ in shape) + 1
        h = max(dy for _, dy in shape) + 1
        return {
            "cells": shape,
            "w": w,
            "h": h,
            "color_idx": random.randint(1, 3) if color_idx is None else color_idx,
            "bom": False,
        }

# memunculkan permata secara acak pada papan permainan
    def _spawn_gems(self, count: int):
        empty_cells = [
            (r, c)
            for r in range(JUMLAH)
            for c in range(JUMLAH)
            if self.board[r][c] == 0 and (r, c) not in self.gems
        ]
        random.shuffle(empty_cells)
        spawned = empty_cells[:count]
        for pos in spawned:
            self.gems.add(pos)
        return spawned

# menampilkan pesan dari Boss selama durasi tertentu
    def _set_boss_pesan(self, teks: str, durasi_ms: int = 2000):
        self.pesan_boss = teks
        self.pesan_sampai = pygame.time.get_ticks() + durasi_ms
      
# mengaktifkan efek Eclipse Blindness
    def activate_blindness(self, turns=2, duration=8.0):
        self.blind_turns_left = max(self.blind_turns_left, turns)
        self.blind_timer = max(self.blind_timer, duration)

# mengatur pergantian jenis serangan Bos
    def _trigger_boss_cycle_attack(self):
        if self.boss.next_attack_type == "BLIND":
            turns = 3 if self.boss.enraged else 2
            dur = 10.5 if self.boss.enraged else 8.0
            self.activate_blindness(turns=turns, duration=dur)
            self.shake_timer = 0.25
            self.shake_intensity = 6
            self.boss.next_attack_type = "STONE"
        else:
            stone_count = 3 if self.boss.enraged else 2
            spawned = self._spawn_boss_obstacles(stone_count)
            self.extra_sfx.play("golem")
            if spawned > 0:
                self.shake_timer = 0.30
                self.shake_intensity = 7
            self.boss.next_attack_type = "BLIND"

# memeriksa apakah balok dapat ditempatkan pada posisi tertentu
    def can_place_piece(self, piece, row: int, col: int) -> bool:
        if piece is None:
            return False
        if piece.get("bom"):
            return 0 <= row < JUMLAH and 0 <= col < JUMLAH
        for dx, dy in piece["cells"]:
            r, c = row + dy, col + dx
            if r < 0 or r >= JUMLAH or c < 0 or c >= JUMLAH:
                return False
            if self.board[r][c] != 0:
                return False
        return True

# Memeriksa apakah suatu balok masih dapat ditempatkan di salah satu bagian papan permainan
    def piece_fits_anywhere(self, piece) -> bool:
        if piece is None:
            return False
        if piece.get("bom"):
            return True
        for r in range(JUMLAH - piece["h"] + 1):
            for c in range(JUMLAH - piece["w"] + 1):
                if self.can_place_piece(piece, r, c):
                    return True
        return False

# Memeriksa seluruh balok yang tersedia pada tiga slot
    def has_any_valid_move(self) -> bool:
        return any(self.piece_fits_anywhere(p) for p in self.tray if p is not None)

# mengisi kembali tiga slot dengan balok baru setelah seluruh balok sebelumnya digunakan
    def refill_tray(self):
        new_tray = [self._make_piece() for _ in range(3)]
        if not any(self.piece_fits_anywhere(p) for p in new_tray):
            fittable = [s for s in BLOCK_SHAPES if self.piece_fits_anywhere(self._make_piece(s))]
            if fittable:
                new_tray[0] = self._make_piece(random.choice(fittable))
        self.tray = new_tray
        self.selected_slot = 0

# menentukan posisi baris dan kolom tujuan ketika pemain sedang menyeret balok menggunakan mouse
    def _drag_target_grid(self, piece, mouse_pos):
        bx, by, cell = self._board_metrics()
        mx, my = mouse_pos
        board_w = cell * JUMLAH
        board_h = cell * JUMLAH

        margin = cell * 1.1
        if not (bx - margin <= mx <= bx + board_w + margin and by - margin <= my <= by + board_h + margin):
            return None

        top_left_x = mx - (piece["w"] * cell) / 2.0
        top_left_y = my - (piece["h"] * cell) / 2.0
        col = int(round((top_left_x - bx) / cell))
        row = int(round((top_left_y - by) / cell))
        return (row, col)

# memperkirakan baris dan kolom yang akan penuh apabila balok ditempatkan pada posisi tertentu
    def _preview_clear_lines(self, piece, row: int, col: int):
        if piece.get("bom"):
            return set(), set()
        placed = {(row + dy, col + dx) for dx, dy in piece["cells"]}
        full_rows = {
            r for r in range(JUMLAH)
            if all(self.board[r][c] != 0 or (r, c) in placed for c in range(JUMLAH))
        }
        full_cols = {
            c for c in range(JUMLAH)
            if all(self.board[r][c] != 0 or (r, c) in placed for r in range(JUMLAH))
        }
        return full_rows, full_cols

# menghasilkan enam partikel pada posisi kotak yang dihapus
    def _spawn_clear_particles(self, r: int, c: int, col_rgb):
        bx, by, cell = self._board_metrics()
        cx_cell = bx + c * cell + cell / 2
        cy_cell = by + r * cell + cell / 2
        for _ in range(6):
            ang = random.uniform(0, 6.28)
            spd = random.uniform(60, 190)
            self.board_particles.append({
                "x": cx_cell, "y": cy_cell,
                "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                "life": 0.45, "max_life": 0.45,
                "r": random.uniform(3, 6.5), "color": col_rgb,
            })

# menghentikan beberapa efek serangan, mengatur animasi ledakan Boss, dan memutar efek suara boss_scream
    def _start_boss_defeat_sequence(self):
        self.boss_aura_queue = 0
        self.blind_turns_left = 0
        self.blind_timer = 0.0
        self.play_world.boss_enraged = False
        self.play_world.boss_hurt_timer = 0.0
        self.dragging_slot = None
        self.boss_defeat_timer = 2.25
        self.boss_exploded_done = False
        self.boss_spark_accum = 0.0
        self.play_world.boss_exploding = True
        self.play_world.boss_explode_progress = 0.0
        self.play_world.boss_defeated = False
        self.extra_sfx.play("boss_scream")

# Penempatan balok dan perhitungan skor
    def place_dragged_piece(self, slot_idx: int, row: int, col: int):
        if self.boss_defeat_timer > 0:
            return False
        piece = self.tray[slot_idx]
        if not self.can_place_piece(piece, row, col):
            return False

        th = THEMES[self._active_play_theme()]
        palette = {1: th["block"], 2: th["block_2"], 3: th["block_3"], -1: th["obstacle"]}
        bx, by, cell = self._board_metrics()

        if not self.god_mode:
            self.moves_left = max(0, self.moves_left - 1)

        garis = 0
        gems_collected_now = 0
        shattered_stones_count = 0
        total_boss_dmg = 0

        if piece.get("bom"):
            terkena = 0
            batu_hancur_bom = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    rr, cc = row + dr, col + dc
                    if 0 <= rr < JUMLAH and 0 <= cc < JUMLAH:
                        val = self.board[rr][cc]
                        if val != 0:
                            terkena += 1
                            if val == -1:
                                batu_hancur_bom += 1
                            self._spawn_clear_particles(rr, cc, (255, 130, 50))
                            self.board[rr][cc] = 0
                        else:
                            self._spawn_clear_particles(rr, cc, (255, 200, 90))
                        if (rr, cc) in self.gems:
                            self.gems.remove((rr, cc))
                            self.permata_terkumpul += 1
                            gems_collected_now += 1

            self.tray[slot_idx] = None
            self.sound.block_cleared()
            self.extra_sfx.play("pop")

            bom_pts = max(30, terkena * 15) if self.boss_active else (terkena * 15)
            self.level_score += bom_pts
            self.total_score += bom_pts
            shattered_stones_count = batu_hancur_bom
            # Khusus Bomb: mengurangi 3 HP Boss
            total_boss_dmg = 3

            if bom_pts > 0:
                self.score_popups.append({
                    "x": bx + col * cell + cell // 2,
                    "y": by + row * cell + cell // 2,
                    "text": f"+{bom_pts}",
                    "color": ORANGE_FIRE,
                    "big": True,
                    "life": 1.0,
                })
        else:
            for dx, dy in piece["cells"]:
                self.board[row + dy][col + dx] = piece["color_idx"]

            self.tray[slot_idx] = None
            self.sound.block_placed()

            full_rows = [r for r in range(JUMLAH) if all(self.board[r][c] != 0 for c in range(JUMLAH))]
            full_cols = [c for c in range(JUMLAH) if all(self.board[r][c] != 0 for r in range(JUMLAH))]
            garis = len(full_rows) + len(full_cols)

            if garis > 0:
                self.combo += 1
                cleared_cells = set()
                for r in full_rows:
                    for c in range(JUMLAH):
                        cleared_cells.add((r, c))
                for c in full_cols:
                    for r in range(JUMLAH):
                        cleared_cells.add((r, c))

                # Hancurkan batu rintangan (-1) yang bertetangga langsung dengan sel yang clear!
                shattered_stones = set()
                for (r, c) in cleared_cells:
                    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < JUMLAH and 0 <= nc < JUMLAH:
                            if self.board[nr][nc] == -1:
                                shattered_stones.add((nr, nc))

                for r, c in cleared_cells:
                    val = self.board[r][c]
                    col_rgb = GOLD if val == -1 else palette.get(val, th["block"])
                    self._spawn_clear_particles(r, c, col_rgb)
                    self.board[r][c] = 0
                    if (r, c) in self.gems:
                        self.gems.remove((r, c))
                        self.permata_terkumpul += 1
                        gems_collected_now += 1

                for (sr, sc) in shattered_stones:
                    self.board[sr][sc] = 0
                    self._spawn_clear_particles(sr, sc, (165, 170, 195))

                shattered_stones_count = len(shattered_stones)

                # Setiap baris/kolom penuh mengurangi 1 HP Boss (berlaku kelipatan)
                total_boss_dmg = garis

                # Poin dihitung saat baris atau kolom penuh terhapus (berlaku juga saat HP Boss berkurang)
                if garis == 1:
                    tambah = 100
                else:
                    tambah = int(100 * garis * 1.5)
                tambah += shattered_stones_count * 35
                self.level_score += tambah
                self.total_score += tambah
                self.sound.block_cleared()

                center_x = LEBAR_PAPAN // 2
                center_y = by + (cell * JUMLAH) // 2
                if garis >= 2:
                    if garis == 2:
                        combo_word, combo_col = "Good!", (110, 245, 255)
                    elif garis == 3:
                        combo_word, combo_col = "Great!", (255, 215, 90)
                    else:
                        combo_word, combo_col = "Amazing!", (255, 130, 245)

                    self.score_popups.append({
                        "x": center_x,
                        "y": center_y - 28,
                        "text": combo_word,
                        "color": combo_col,
                        "big": True,
                        "life": 1.15,
                    })

                self.score_popups.append({
                    "x": center_x,
                    "y": center_y + (6 if garis >= 2 else 0),
                    "text": f"+{tambah}",
                    "color": (255, 240, 120),
                    "life": 0.95,
                })
            else:
                self.combo = 0
                total_boss_dmg = 0

        if gems_collected_now > 0:
            gem_bonus = gems_collected_now * 50
            self.level_score += gem_bonus
            self.total_score += gem_bonus

        # Hitung mundur durasi Eclipse Blindness
        if self.blind_turns_left > 0:
            self.blind_turns_left -= 1
            if self.blind_turns_left <= 0:
                self.blind_timer = 0.0

        # Serang Boss jika aktif
        trigger_desperation_mg = False
        if self.boss_active and total_boss_dmg > 0:
            hp_sebelum = self.boss.hp
            just_enraged, trigger_desperation_mg = self.boss.serang(total_boss_dmg)
            hp_hilang = hp_sebelum - self.boss.hp

            if hp_hilang > 0:
                self.shake_timer = 0.28
                self.shake_intensity = 8 if hp_hilang >= 8 else 5
                dmg_label = f"-{hp_hilang} HP"
                self.score_popups.append({
                    "x": LEBAR_PAPAN // 2,
                    "y": 122,
                    "text": dmg_label,
                    "color": GOLD,
                    "big": True,
                    "life": 1.25,
                })

                if not self.boss.kalah():
                    self._emit_boss_damage_aura()
                    if hp_hilang > 1:
                        self.boss_aura_queue += min(3, hp_hilang - 1)
                        self.boss_aura_cooldown = 0.32

            if just_enraged:
                self.play_world.boss_enraged = True
                self.shake_timer = 0.55
                self.shake_intensity = 12
                self.extra_sfx.play("boss_scream")
                # Ledakan Eclipse Blindness langsung saat memasuki Fase Marah!
                self.activate_blindness(turns=2, duration=9.5)

            if self.boss.kalah():
                self._start_boss_defeat_sequence()
                return True

        # Siklus serangan balik Boss (tiap 3 langkah normal, atau tiap 2 langkah saat HP < 25)
        if self.boss_active and not self.boss.kalah():
            self.boss.moves_until_attack -= 1
            if self.boss.moves_until_attack <= 0:
                self._trigger_boss_cycle_attack()
                self.boss.moves_until_attack = 2 if self.boss.enraged else 3

            # Permata tambahan muncul berkala untuk bantu menyerang Boss
            self.boss_crystal_moves -= 1
            if self.boss_crystal_moves <= 0:
                spawned_crystals = self._spawn_gems(1)
                for sr, sc_cell in spawned_crystals:
                    self._spawn_clear_particles(sr, sc_cell, (70, 235, 255))
                self.boss_crystal_moves = random.randint(3, 5)

        # Cek menang level biasa (non-boss)
        if not self.boss_active and self.level_score >= self.level_target:
            self.complete_current_level()
            return True

        # Update slot terpilih & refill jika semua 3 slot sudah dipakai
        if all(p is None for p in self.tray):
            self.refill_tray()
        else:
            for i in range(3):
                if self.tray[i] is not None:
                    self.selected_slot = i
                    break

        # Setiap 5 HP berkurang, Boss memberikan minigame acak dengan efek "blind"
        if self.boss_active and trigger_desperation_mg and not self.boss.kalah():
            self._launch_boss_random_blind_minigame()
            return True

        # Cek Game Over bila langkah habis ATAU tidak ada balok tersisa yang muat
        if self.moves_left <= 0:
            self.game_over_reason = "Langkah habis!"
            self.sound.game_over()
            self.overlay = "GAME_OVER"
        elif not self.has_any_valid_move():
            self.game_over_reason = "Tidak ada ruang tersisa!"
            self.sound.game_over()
            self.overlay = "GAME_OVER"

        return True

# Menghasilkan efek aura kosmik dan partikel ketika Boss menerima serangan
    def _emit_boss_damage_aura(self):
        self.play_world.trigger_cosmic_aura(shout_text="", sfx_key="boss_scream")
        for _ in range(10):
            ang = random.uniform(0, 6.28)
            spd = random.uniform(45, 130)
            self.board_particles.append({
                "x": 184 + random.uniform(-120, 120),
                "y": 36 + random.uniform(-8, 8),
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd,
                "life": 0.55,
                "max_life": 0.55,
                "r": random.uniform(3, 5.5),
                "color": random.choice([(180, 80, 255), (85, 210, 255), (255, 235, 255)]),
            })

# memunculkan batu rintangan pada kotak kosong di papan permainan
    def _spawn_boss_obstacles(self, count: int) -> int:
        empty_cells = [
            (r, c) for r in range(JUMLAH) for c in range(JUMLAH)
            if self.board[r][c] == 0 and (r, c) not in self.gems
        ]
        random.shuffle(empty_cells)
        bx, by, cell = self._board_metrics()
        targets = empty_cells[:count]
        for r, c in targets:
            self.board[r][c] = -1
            cx_cell = bx + c * cell + cell / 2
            cy_cell = by + r * cell + cell / 2
            for _ in range(7):
                ang = random.uniform(0, 6.28)
                spd = random.uniform(50, 145)
                self.board_particles.append({
                    "x": cx_cell, "y": cy_cell,
                    "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                    "life": 0.48, "max_life": 0.48,
                    "r": random.uniform(3, 6), "color": (160, 165, 190),
                })
        return len(targets)
      
# BUILD & SYNC UI
# membuat seluruh tombol dan komponen antarmuka (UI) yang digunakan dalam game BoomSquare
    def _build_ui(self):
        th = THEMES[self.home_bg_theme] # Tombol menu utama
        cx = LEBAR_PAPAN // 2

    # Tombol pemilihan level
        self.btn_play = UIButton((cx - 115, 268, 230, 54), "PLAY", bg=th["block"], fg=WHITE, icon="play", font_size=21)
        self.btn_setting = UIButton((cx - 115, 340, 230, 50), "SETTING", bg=th["block_2"], fg=WHITE, icon="settings", font_size=18)
        self.btn_exit = UIButton((cx - 115, 408, 230, 50), "EXIT", bg=(210, 75, 85), fg=WHITE, icon="exit", font_size=18)

        self.btn_lvl_back = UIButton((16, 16, 46, 42), "", bg=th["block"], fg=WHITE, radius=12, icon="back")
        self.level_rects = [
            pygame.Rect(30 + (idx % LEVELS_PER_MAP) * 222, 104 + (idx // LEVELS_PER_MAP) * 106, 198, 72)
            for idx in range(TOTAL_LEVELS)
        ]
    
        # Tombol pause
        pth = THEMES[self._active_play_theme()]
        self.btn_pause = UIButton((LEBAR_PAPAN - 56, 8, 42, 36), "", bg=pth["block"], fg=WHITE, radius=12, icon="pause")

        # Settings overlay
        self.slider_music = UISlider(115, 248, 250, value=self.sound.music_volume, accent=th["block"])
        self.slider_sfx = UISlider(115, 322, 250, value=self.sound.sfx_volume, accent=th["block_2"])
        self.btn_mute = UIButton((115, 374, 250, 44), "MUTE AUDIO: OFF", bg=(105, 110, 130), fg=WHITE, radius=12, font_size=15)
        self.btn_close_overlay = UIButton((165, 456, 150, 44), "TUTUP", bg=th["block"], fg=WHITE, radius=12, font_size=16)

        # Developer Mode overlay (kode: 161226)
        self.btn_dev_unlock = UIButton((82, 212, 316, 36), "BUKA SEMUA LEVEL (1-10) & BG", bg=(75, 165, 115), fg=WHITE, radius=10, font_size=13)
        self.btn_dev_lava = UIButton((82, 256, 152, 36), "KE MAP LAVA", bg=(220, 85, 45), fg=WHITE, radius=10, font_size=13)
        self.btn_dev_boss = UIButton((246, 256, 152, 36), "KE BOSS (LV.10)", bg=(165, 65, 220), fg=WHITE, radius=10, font_size=13)
        self.btn_dev_god = UIButton((82, 300, 316, 36), "GOD MODE (LANGKAH ∞): OFF", bg=(85, 115, 175), fg=WHITE, radius=10, font_size=13)
        self.btn_dev_bomb = UIButton((82, 344, 152, 36), "DAPAT BALOK BOM", bg=(230, 125, 45), fg=WHITE, radius=10, font_size=12)
        self.btn_dev_clear_obs = UIButton((246, 344, 152, 36), "HAPUS BATU", bg=(95, 145, 165), fg=WHITE, radius=10, font_size=12)
        self.btn_dev_boss_dmg = UIButton((82, 388, 152, 36), "BOSS -10 HP", bg=(205, 55, 85), fg=WHITE, radius=10, font_size=13)
        self.btn_dev_boss_rage = UIButton((246, 388, 152, 36), "BOSS HP 25 (MARAH)", bg=(180, 40, 110), fg=WHITE, radius=10, font_size=12)
        self.btn_dev_win = UIButton((82, 432, 316, 36), "MENANG LEVEL INSTAN", bg=(65, 185, 130), fg=WHITE, radius=10, font_size=13)
        self.btn_dev_close = UIButton((165, 482, 150, 40), "TUTUP", bg=(120, 120, 145), fg=WHITE, radius=12, font_size=15)

        # Pause overlay
        self.btn_resume = UIButton((125, 215, 230, 46), "LANJUTKAN", bg=(75, 185, 115), fg=WHITE, radius=14, font_size=18)
        self.btn_restart = UIButton((125, 273, 230, 44), "ULANGI LEVEL", bg=pth["block_2"], fg=WHITE, radius=14, font_size=17)
        self.btn_pause_set = UIButton((125, 329, 230, 44), "SETTING", bg=(125, 125, 155), fg=WHITE, radius=14, font_size=17)
        self.btn_to_levels = UIButton((125, 385, 230, 44), "PILIH LEVEL", bg=pth["block"], fg=WHITE, radius=14, font_size=17)
        self.btn_to_home = UIButton((125, 441, 230, 44), "MENU UTAMA", bg=(205, 75, 85), fg=WHITE, radius=14, font_size=17)

        # Level Clear / Transition overlay
        self.btn_clear_primary = UIButton((105, 352, 270, 50), "LEVEL BERIKUTNYA", bg=(75, 185, 115), fg=WHITE, radius=14, font_size=17)
        self.btn_clear_menu = UIButton((125, 418, 230, 44), "PILIH LEVEL", bg=(135, 135, 155), fg=WHITE, radius=14, font_size=16)

        # Game Over overlay
        self.btn_retry_lvl = UIButton((125, 330, 230, 48), "ULANGI LEVEL", bg=(230, 110, 70), fg=WHITE, radius=14, font_size=18)
        self.btn_over_levels = UIButton((125, 392, 230, 44), "PILIH LEVEL", bg=(110, 135, 185), fg=WHITE, radius=14, font_size=16)
        self.btn_over_home = UIButton((125, 450, 230, 44), "MENU UTAMA", bg=(145, 145, 165), fg=WHITE, radius=14, font_size=16)

        # Minigame Result overlay
        self.btn_mg_primary = UIButton((105, 352, 270, 50), "LANJUT KE MAP BARU", bg=(75, 185, 115), fg=WHITE, radius=14, font_size=16)
        self.btn_mg_menu = UIButton((125, 418, 230, 44), "PILIH LEVEL", bg=(135, 135, 155), fg=WHITE, radius=14, font_size=16)

# menyesuaikan warna tombol dengan tema yang sedang aktif
    def _sync_theme_buttons(self):
        th = THEMES[self.home_bg_theme]
        self.btn_play.bg = th["block"]
        self.btn_setting.bg = th["block_2"]
        self.btn_lvl_back.bg = th["block"]
        self.btn_close_overlay.bg = th["block"]
        self.slider_music.accent = th["block"]
        self.slider_sfx.accent = th["block_2"]

        pth = THEMES[self._active_play_theme()]
        self.btn_pause.bg = CRIMSON if (self.boss_active and self.boss.enraged) else pth["block"]
        self.btn_restart.bg = pth["block_2"]
        self.btn_to_levels.bg = pth["block"]

# menampilkan pesan singkat atau notifikasi sementara di dalam permainan
    def show_toast(self, msg: str, duration: float = 2.8):
        self.toast_text = msg
        self.toast_timer = duration

# mengganti background pada halaman utama
    def set_home_background(self, theme_name: str):
        if theme_name in self.unlocked_bgs:
            self.home_bg_theme = theme_name
            self.home_world = InteractiveWorld(theme_name, self.extra_sfx, mode="full", is_boss=False)
            self._sync_theme_buttons()
            self.sound.button_click()
            self.show_toast(f"Background Home diubah ke map {theme_name}!")
        else:
            self.sound.wrong_answer()
            self.show_toast(f"Selesaikan map {theme_name} untuk membuka background ini!")
          
# memulai level dan mengatur ulang kondisi permainan
    def start_level(self, level: int):
        self.simpan_progres()  # catat skor dari permainan sebelumnya
        self.current_level = max(1, min(TOTAL_LEVELS, level))
        self.boss_active = MODE_BOSS or (self.current_level == TOTAL_LEVELS)
        self.play_world = InteractiveWorld(
            self._active_play_theme(),
            self.extra_sfx,
            mode="habitat",
            is_boss=self.boss_active,
        )
        self.board = [[0 for _ in range(JUMLAH)] for _ in range(JUMLAH)]
        self.level_score = 0
        self.level_target = LEVEL_TARGETS.get(self.current_level, 300 + self.current_level * 100)
        self.moves_max = LEVEL_MOVES.get(self.current_level, 25)
        self.moves_left = self.moves_max
        self.combo = 0
        self.game_over_reason = ""
        self.gems = set()
        self.permata_terkumpul = 0
        self.selected_slot = 0
        self.dragging_slot = None
        self.board_particles = []
        self.score_popups = []

        self.boss_aura_queue = 0
        self.boss_aura_cooldown = 0.0
        self.boss_crystal_moves = 0
        self.boss_defeat_timer = 0.0
        self.boss_exploded_done = False
        self.boss_spark_accum = 0.0
        self.blind_turns_left = 0
        self.blind_timer = 0.0
        self.blind_alpha_mult = 0.0
        self.shake_timer = 0.0
        self.shake_intensity = 0
        self.pesan_boss = ""
        self.pesan_sampai = 0
        self.minigame_source = "transition"
        self.play_world.boss_enraged = False
        self.play_world.boss_exploding = False
        self.play_world.boss_defeated = False
        self.play_world.boss_hurt_timer = 0.0

        if self.boss_active:
            for r, c in BOSS_INITIAL_OBSTACLES:
                if 0 <= r < JUMLAH and 0 <= c < JUMLAH:
                    self.board[r][c] = -1
            self.boss.reset()
            self.boss_crystal_moves = random.randint(3, 5)
        else:
            obstacle_count = max(0, min(5, (self.current_level - 1) // 2))
            rng = random.Random(self.current_level * 99)
            placed = 0
            while placed < obstacle_count:
                r, c = rng.randint(1, JUMLAH - 2), rng.randint(1, JUMLAH - 2)
                if self.board[r][c] == 0:
                    self.board[r][c] = -1
                    placed += 1

        self._spawn_gems(JUMLAH_PERMATA_STAGE)
        self.refill_tray()
        self.state = "PLAY"
        self.overlay = None
        self._sync_theme_buttons()

        if self.boss_active:
            self.sound.boss_battle()
        else:
            self.sound.background_music()

# mengambil data kemajuan pemain dari file penyimpanan melalui modul data_manager
    def muat_progres(self):
        """Isi kemajuan pemain dari file save.json."""
        data = data_manager.muat_progres()
        self.max_unlocked_level = min(data["max_unlocked_level"], TOTAL_LEVELS)
        self.level_stars = data["level_stars"]
        self.completed_maps = {m for m in data["completed_maps"] if m in THEMES}
        terbuka = {m for m in data["unlocked_bgs"] if m in THEMES}
        self.unlocked_bgs = {DEFAULT_THEME} | terbuka

# menyimpan perkembangan permainan pemain
    def simpan_progres(self):
        """Tulis kemajuan ke save.json dan skor tertinggi ke highscore.txt."""
        if getattr(self, "god_mode", False):
            return  # mode developer tidak ikut disimpan
        try:
            data_manager.simpan_progres({
                "max_unlocked_level": self.max_unlocked_level,
                "level_stars": self.level_stars,
                "completed_maps": self.completed_maps,
                "unlocked_bgs": self.unlocked_bgs,
            })
            self.highscore = data_manager.simpan_highscore(self.total_score)
        except OSError:
            pass  # gagal menulis file tidak boleh menghentikan game

# menentukan jumlah bintang yang diperoleh pemain setelah menyelesaikan level berdasarkan sisa langkah
    def calculate_level_stars(self) -> int:
        if self.moves_left >= 10:
            return 3
        if self.moves_left >= 5:
            return 2
        return 1

# dijalankan ketika pemain berhasil menyelesaikan level
    def complete_current_level(self):
        self.dragging_slot = None
        self.blind_turns_left = 0
        self.blind_timer = 0.0
        self.sound.level_up()
        map_now = get_theme_for_level(self.current_level)

        earned_stars = self.calculate_level_stars()
        self.last_level_stars = earned_stars
        prev_best = self.level_stars.get(self.current_level, 0)
        if earned_stars > prev_best:
            self.level_stars[self.current_level] = earned_stars

        if has_map_transition_after(self.current_level):
            self.pending_transition = get_transition_pair(self.current_level)
            self.completed_maps.add(map_now)
            self.unlocked_bgs.add(map_now)
            self.btn_clear_primary.text = "MULAI MINIGAME"
            self.btn_clear_primary.bg = (70, 155, 225)
        elif self.current_level == TOTAL_LEVELS:
            self.pending_transition = None
            self.completed_maps.add(map_now)
            self.unlocked_bgs.add(map_now)
            self.sound.win()
            self.btn_clear_primary.text = "MAIN DARI AWAL"
            self.btn_clear_primary.bg = (75, 185, 115)
        else:
            self.pending_transition = None
            if self.current_level >= self.max_unlocked_level:
                self.max_unlocked_level = self.current_level + 1
            self.btn_clear_primary.text = "LEVEL BERIKUTNYA"
            self.btn_clear_primary.bg = (75, 185, 115)

        self.overlay = "LEVEL_CLEAR"
        self.simpan_progres()

# memilih mini game secara acak dari daftar mini game Boss
    def _pick_random_boss_minigame(self) -> dict:
        candidates = [
            cfg for cfg in BOSS_RANDOM_MINIGAME_POOL
            if cfg.get("kind") != self.last_boss_mg_kind
        ]
        if not candidates:
            candidates = list(BOSS_RANDOM_MINIGAME_POOL)
        chosen = random.choice(candidates)
        self.last_boss_mg_kind = chosen.get("kind")
        return chosen

# memulai mini game acak ketika pemain menghadapi Boss
    def _launch_boss_random_blind_minigame(self):
        self.dragging_slot = None
        self.minigame_source = "boss"
        # Aktifkan efek blind pada map utama Boss juga (seluruh map gelap kecuali kursor pengguna)
        self.activate_blindness(turns=2, duration=9.0)
        cfg = self._pick_random_boss_minigame()
        self.sound.mini_game_start()
        self.active_minigame = self._create_minigame(cfg, blind_mode=True)
        self.state = "MINIGAME"
        self.overlay = None

# membuat objek mini game berdasarkan jenis yang telah ditentukan
    def _create_minigame(self, cfg: dict, blind_mode: bool = False):
        kind = cfg.get("kind", "matematika")
        self.last_minigame_kind = kind
        if kind == "matematika":
            return MiniGameMatematika(
                LEBAR_PAPAN,
                TINGGI_LAYAR,
                durasi=cfg.get("durasi", 45),
                target=cfg.get("target", 5),
                tingkat=cfg.get("tingkat", 2),
                sound=self.sound,
                blind_mode=blind_mode,
            )
        return EmbeddedMinigameAdapter(kind, cfg.get("title", "Minigame"), self, blind_mode=blind_mode)

# memulai mini game ketika pemain akan berpindah dari satu map ke map berikutnya
    def start_transition_minigame(self):
        pair = self.pending_transition or get_transition_pair(self.current_level)
        if not pair:
            return
        self.minigame_source = "transition"
        cfg = TRANSITION_MINIGAME_INFO.get(
            pair, {"kind": "matematika", "durasi": 45, "target": 5, "tingkat": 2}
        )
        self.sound.mini_game_start()
        self.active_minigame = self._create_minigame(cfg)
        self.state = "MINIGAME"
        self.overlay = None

# mengatur hasil setelah mini game selesai, baik mini game pada pertarungan Boss maupun mini game perpindahan map
    def _finish_minigame(self):
        mg = self.active_minigame
        self.last_minigame_won = bool(mg.berhasil)
        self.last_minigame_correct = mg.benar
        self.last_minigame_target = mg.target
        timed_out = bool(getattr(mg, "timed_out", False))
        self.active_minigame = None

        if self.minigame_source == "boss":
            if self.last_minigame_won:
                self.sound.correct_answer()
                diberikan = False
                for i in range(3):
                    if self.tray[i] is not None:
                        self.tray[i] = self._make_piece(bom=True)
                        self.selected_slot = i
                        diberikan = True
                        break
                if not diberikan:
                    self.refill_tray()
                    self.tray[0] = self._make_piece(bom=True)
                    self.selected_slot = 0
            else:
                self.sound.wrong_answer()
                self._spawn_boss_obstacles(2)
                if timed_out and not self.god_mode:
                    self.moves_left = max(0, self.moves_left - 10)

            self.minigame_source = "transition"
            self.state = "PLAY"
            self.overlay = None
            if self.moves_left <= 0:
                self.game_over_reason = "Langkah habis! Coba lagi dengan strategi baru."
                self.sound.game_over()
                self.overlay = "GAME_OVER"
            elif not self.has_any_valid_move():
                self.game_over_reason = "Tidak ada ruang tersisa untuk balok!"
                self.sound.game_over()
                self.overlay = "GAME_OVER"
            return

        if self.last_minigame_won:
            self.sound.level_up()
            next_lvl = min(TOTAL_LEVELS, self.current_level + 1)
            if next_lvl > self.max_unlocked_level:
                self.max_unlocked_level = next_lvl
            next_map = get_theme_for_level(next_lvl)
            self.btn_mg_primary.text = f"MASUK MAP {next_map.upper()}"
            self.btn_mg_primary.bg = (75, 185, 115)
        else:
            self.sound.wrong_answer()
            self.btn_mg_primary.text = "COBA MINIGAME LAGI"
            self.btn_mg_primary.bg = (230, 115, 65)

        self.overlay = "MINIGAME_RESULT"

# EVENT HANDLING & RESPONSIVE CURSOR
# menentukan tombol mana saja yang aktif berdasarkan kondisi permainan saat ini
    def _active_buttons(self):
        if self.overlay == "DEV_MODE":
            return (
                self.btn_dev_unlock,
                self.btn_dev_lava,
                self.btn_dev_boss,
                self.btn_dev_god,
                self.btn_dev_bomb,
                self.btn_dev_clear_obs,
                self.btn_dev_boss_dmg,
                self.btn_dev_boss_rage,
                self.btn_dev_win,
                self.btn_dev_close,
            )
        if self.overlay == "SETTINGS":
            return (self.btn_mute, self.btn_close_overlay)
        if self.overlay == "PAUSE":
            return (self.btn_resume, self.btn_restart, self.btn_pause_set, self.btn_to_levels, self.btn_to_home)
        if self.overlay == "LEVEL_CLEAR":
            return (self.btn_clear_primary, self.btn_clear_menu)
        if self.overlay == "GAME_OVER":
            return (self.btn_retry_lvl, self.btn_over_levels, self.btn_over_home)
        if self.overlay == "MINIGAME_RESULT":
            return (self.btn_mg_primary, self.btn_mg_menu)
        if self.state == "HOME":
            return (self.btn_play, self.btn_setting, self.btn_exit)
        if self.state == "LEVEL_SELECT":
            return (self.btn_lvl_back,)
        if self.state == "PLAY":
            return (self.btn_pause,)
        return ()

# membaca dan memproses berbagai tindakan yang dilakukan melalui keyboard dan mouse
    def handle_events(self, dt):
        mouse_pos = self.to_logical(pygame.mouse.get_pos())
        self.drag_pos = mouse_pos

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                    continue
                if self.dev_unlocked and event.key == pygame.K_F12 and self.state != "MINIGAME":
                    self.dragging_slot = None
                    self.overlay = None if self.overlay == "DEV_MODE" else "DEV_MODE"
                    self.sound.button_click()
                    continue

                if self.state != "MINIGAME" and self.overlay != "DEV_MODE":
                    digit_ch = ""
                    if pygame.K_0 <= event.key <= pygame.K_9:
                        digit_ch = str(event.key - pygame.K_0)
                    elif pygame.K_KP0 <= event.key <= pygame.K_KP9:
                        digit_ch = str(event.key - pygame.K_KP0)
                    elif event.unicode and "0" <= event.unicode <= "9":
                        digit_ch = event.unicode
                    if digit_ch:
                        self.dev_code_buffer = (self.dev_code_buffer + digit_ch)[-6:]
                        if self.dev_code_buffer == "161226":
                            self.dev_code_buffer = ""
                            self.dev_unlocked = True
                            self.dragging_slot = None
                            self.overlay = "DEV_MODE"
                            self.sound.level_up()
                            continue

                if event.key == pygame.K_r and self.overlay in ("GAME_OVER", "LEVEL_CLEAR"):
                    self.sound.button_click()
                    if self.overlay == "LEVEL_CLEAR" and self.current_level == TOTAL_LEVELS:
                        self.start_level(1)
                    else:
                        self.start_level(self.current_level)
                    continue
                if event.key == pygame.K_ESCAPE:
                    if self.overlay == "DEV_MODE":
                        self.overlay = None
                    elif self.state == "MINIGAME" and self.overlay is None:
                        if self.minigame_source == "boss":
                            self.show_toast("Selesaikan minigame Boss terlebih dahulu!")
                        else:
                            self.active_minigame = None
                            self.state = "PLAY"
                            self.overlay = "LEVEL_CLEAR"
                    elif self.overlay == "SETTINGS":
                        self.overlay = "PAUSE" if self.state == "PLAY" else None
                    elif self.overlay == "PAUSE":
                        self.overlay = None
                        self.sound.resume_music()
                    elif self.state == "PLAY" and self.overlay is None and self.boss_defeat_timer <= 0:
                        self.dragging_slot = None
                        self.overlay = "PAUSE"
                        self.sound.pause_music()
                    elif self.state == "LEVEL_SELECT":
                        self.state = "HOME"
                    continue

            ev_pos = self.to_logical(event.pos) if hasattr(event, "pos") else mouse_pos
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.click_ripples.append({"x": ev_pos[0], "y": ev_pos[1], "r": 4.0, "life": 0.25})

            if self.overlay == "DEV_MODE":
                self._handle_dev_mode_event(event, ev_pos)
                continue
            if self.overlay == "SETTINGS":
                self._handle_settings_event(event, ev_pos)
                continue
            if self.overlay == "PAUSE":
                self._handle_pause_event(event, ev_pos)
                continue
            if self.overlay == "LEVEL_CLEAR":
                self._handle_level_clear_event(event, ev_pos)
                continue
            if self.overlay == "GAME_OVER":
                self._handle_game_over_event(event, ev_pos)
                continue
            if self.overlay == "MINIGAME_RESULT":
                self._handle_minigame_result_event(event, ev_pos)
                continue

            if self.state == "MINIGAME" and self.active_minigame is not None:
                if hasattr(self.active_minigame, "set_cursor_pos"):
                    self.active_minigame.set_cursor_pos(mouse_pos)
                self.active_minigame.handle_event(event)
                continue

            if self.state == "HOME":
                self._handle_home_event(event, ev_pos)
            elif self.state == "LEVEL_SELECT":
                self._handle_level_select_event(event, ev_pos)
            elif self.state == "PLAY":
                self._handle_play_event(event, ev_pos)

        any_hover = False
        for btn in self._active_buttons():
            btn.update(mouse_pos, dt)
            if btn.hover:
                any_hover = True

        if not any_hover:
            if self.overlay == "SETTINGS":
                any_hover = self.slider_music.is_hovered(mouse_pos) or self.slider_sfx.is_hovered(mouse_pos)
            elif self.overlay is None:
                if self.state == "HOME":
                    any_hover = any(
                        self._home_bg_pill_rect(i).collidepoint(mouse_pos) for i in range(len(THEME_ORDER))
                    ) or self.home_world.is_hovering_interactive(mouse_pos)
                elif self.state == "LEVEL_SELECT":
                    any_hover = any(r.collidepoint(mouse_pos) for r in self.level_rects)
                elif self.state == "PLAY" and self.boss_defeat_timer <= 0:
                    hovering_tray = any(
                        self.tray[i] is not None and self._tray_slot_rect(i).collidepoint(mouse_pos)
                        for i in range(3)
                    )
                    any_hover = (
                        self.dragging_slot is not None
                        or hovering_tray
                        or self.play_world.is_hovering_interactive(mouse_pos)
                    )
        self._set_cursor(any_hover)

# mengatur interaksi pemain pada halaman utama
    def _handle_home_event(self, event, pos):
        if self.btn_play.handle_event(event, pos):
            self.sound.button_click()
            self.state = "LEVEL_SELECT"
            return
        if self.btn_setting.handle_event(event, pos):
            self.sound.button_click()
            self.overlay = "SETTINGS"
            return
        if self.btn_exit.handle_event(event, pos):
            self.sound.button_click()
            self.running = False
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for idx, name in enumerate(THEME_ORDER):
                if self._home_bg_pill_rect(idx).collidepoint(pos):
                    self.set_home_background(name)
                    return
            self.home_world.handle_click(pos)

# mengatur interaksi pada halaman pemilihan level
    def _handle_level_select_event(self, event, pos):
        if self.btn_lvl_back.handle_event(event, pos):
            self.sound.button_click()
            self.state = "HOME"
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for idx, rect in enumerate(self.level_rects):
                lvl = idx + 1
                if rect.collidepoint(pos):
                    if lvl <= self.max_unlocked_level:
                        self.sound.button_click()
                        self.start_level(lvl)
                    else:
                        self.sound.wrong_answer()
                        prev_lvl = lvl - 1
                        if has_map_transition_after(prev_lvl):
                            self.show_toast(f"Selesaikan Level {prev_lvl} & Minigame Pindah Map dulu!")
                        else:
                            self.show_toast(f"Selesaikan Level {prev_lvl} terlebih dahulu!")
                    return

# mengatur interaksi pemain ketika permainan utama sedang berlangsung
    def _handle_play_event(self, event, pos):
        if self.boss_defeat_timer > 0:
            return
        if self.dragging_slot is None:
            if self.btn_pause.handle_event(event, pos):
                self.sound.button_click()
                self.sound.pause_music()
                self.overlay = "PAUSE"
                return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for idx in range(3):
                if self.tray[idx] is not None and self._tray_slot_rect(idx).collidepoint(pos):
                    self.selected_slot = idx
                    self.dragging_slot = idx
                    self.drag_pos = pos
                    self.sound.button_click()
                    return
            self.play_world.handle_click(pos)

        elif event.type == pygame.MOUSEMOTION:
            if self.dragging_slot is not None:
                self.drag_pos = pos

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.dragging_slot is not None:
                slot = self.dragging_slot
                piece = self.tray[slot]
                target = self._drag_target_grid(piece, pos)
                self.dragging_slot = None
                if target is not None and self.can_place_piece(piece, target[0], target[1]):
                    self.place_dragged_piece(slot, target[0], target[1])
                else:
                    self.sound.wrong_answer()

# mengatur seluruh tombol pada Developer Mode
    def _handle_dev_mode_event(self, event, pos):
        if self.btn_dev_unlock.handle_event(event, pos):
            self.sound.level_up()
            self.max_unlocked_level = TOTAL_LEVELS
            self.unlocked_bgs = set(THEME_ORDER)
            self.show_toast("DEV: Semua Level (1-10) & Background terbuka!")
        elif self.btn_dev_lava.handle_event(event, pos):
            self.sound.button_click()
            self.max_unlocked_level = max(self.max_unlocked_level, 7)
            self.start_level(7)
        elif self.btn_dev_boss.handle_event(event, pos):
            self.sound.button_click()
            self.max_unlocked_level = TOTAL_LEVELS
            self.start_level(TOTAL_LEVELS)
        elif self.btn_dev_god.handle_event(event, pos):
            self.sound.button_click()
            self.god_mode = not self.god_mode
            self.btn_dev_god.text = f"GOD MODE (LANGKAH ∞): {'ON' if self.god_mode else 'OFF'}"
            self.btn_dev_god.bg = (65, 185, 115) if self.god_mode else (85, 115, 175)
            if self.god_mode and self.state == "PLAY":
                self.moves_left = self.moves_max
        elif self.btn_dev_bomb.handle_event(event, pos):
            self.sound.button_click()
            if self.state != "PLAY":
                self.start_level(self.current_level)
            self.tray[0] = self._make_piece(bom=True)
            self.selected_slot = 0
            self.overlay = None
        elif self.btn_dev_clear_obs.handle_event(event, pos):
            self.sound.button_click()
            for r in range(JUMLAH):
                for c in range(JUMLAH):
                    if self.board[r][c] == -1:
                        self.board[r][c] = 0
            if self.state == "PLAY":
                self.overlay = None
        elif self.btn_dev_boss_dmg.handle_event(event, pos):
            self.sound.button_click()
            if not (self.state == "PLAY" and self.boss_active):
                self.max_unlocked_level = TOTAL_LEVELS
                self.start_level(TOTAL_LEVELS)
            hp_sebelum = self.boss.hp
            just_enraged, trigger_mg = self.boss.serang(10)
            if hp_sebelum > self.boss.hp and not self.boss.kalah():
                self._emit_boss_damage_aura()
            if just_enraged:
                self.play_world.boss_enraged = True
                self.activate_blindness(turns=2, duration=9.5)
            self.overlay = None
            if self.boss.kalah():
                self._start_boss_defeat_sequence()
            elif trigger_mg:
                self._launch_boss_random_blind_minigame()
        elif self.btn_dev_boss_rage.handle_event(event, pos):
            self.sound.button_click()
            if not (self.state == "PLAY" and self.boss_active):
                self.max_unlocked_level = TOTAL_LEVELS
                self.start_level(TOTAL_LEVELS)
            selisih = max(0, self.boss.hp - 25)
            if selisih > 0:
                just_enraged, _ = self.boss.serang(selisih)
                self._emit_boss_damage_aura()
                if just_enraged:
                    self.play_world.boss_enraged = True
                    self.activate_blindness(turns=2, duration=9.5)
            self.overlay = None
        elif self.btn_dev_win.handle_event(event, pos):
            self.sound.button_click()
            if self.state != "PLAY":
                self.start_level(self.current_level)
            self.overlay = None
            if self.boss_active:
                self.boss.hp = 0
                self._start_boss_defeat_sequence()
            else:
                self.level_score = max(self.level_score, self.level_target)
                self.complete_current_level()
        elif self.btn_dev_close.handle_event(event, pos):
            self.sound.button_click()
            self.overlay = None

# mengatur interaksi pada halaman pengaturan suara
    def _handle_settings_event(self, event, pos):
        if self.slider_music.handle_event(event, pos):
            self.sound.set_music_volume(self.slider_music.value)
        if self.slider_sfx.handle_event(event, pos):
            self.sound.set_sfx_volume(self.slider_sfx.value)
        if self.btn_mute.handle_event(event, pos):
            muted = self.sound.toggle_mute()
            self.btn_mute.text = f"MUTE AUDIO: {'ON' if muted else 'OFF'}"
            if not muted:
                self.sound.button_click()
        if self.btn_close_overlay.handle_event(event, pos):
            self.sound.button_click()
            self.overlay = "PAUSE" if self.state == "PLAY" else None

# mengatur tindakan pemain ketika permainan sedang dijeda
    def _handle_pause_event(self, event, pos):
        if self.btn_resume.handle_event(event, pos):
            self.sound.button_click()
            self.sound.resume_music()
            self.overlay = None
        elif self.btn_restart.handle_event(event, pos):
            self.sound.button_click()
            self.sound.resume_music()
            self.start_level(self.current_level)
        elif self.btn_pause_set.handle_event(event, pos):
            self.sound.button_click()
            self.overlay = "SETTINGS"
        elif self.btn_to_levels.handle_event(event, pos):
            self.sound.button_click()
            self.sound.resume_music()
            self.sound.background_music()
            self.overlay = None
            self.state = "LEVEL_SELECT"
        elif self.btn_to_home.handle_event(event, pos):
            self.sound.button_click()
            self.sound.resume_music()
            self.sound.background_music()
            self.overlay = None
            self.state = "HOME"

# mengatur interaksi setelah pemain berhasil menyelesaikan suatu level
    def _handle_level_clear_event(self, event, pos):
        if self.btn_clear_primary.handle_event(event, pos):
            self.sound.button_click()
            if has_map_transition_after(self.current_level):
                self.start_transition_minigame()
            elif self.current_level < TOTAL_LEVELS:
                self.start_level(self.current_level + 1)
            else:
                self.start_level(1)
        elif self.btn_clear_menu.handle_event(event, pos):
            self.sound.button_click()
            self.overlay = None
            self.state = "LEVEL_SELECT"

# mengatur tindakan pemain ketika permainan berakhir karena kekalahan
    def _handle_game_over_event(self, event, pos):
        if self.btn_retry_lvl.handle_event(event, pos):
            self.sound.button_click()
            self.start_level(self.current_level)
        elif self.btn_over_levels.handle_event(event, pos):
            self.sound.button_click()
            self.sound.background_music()
            self.overlay = None
            self.state = "LEVEL_SELECT"
        elif self.btn_over_home.handle_event(event, pos):
            self.sound.button_click()
            self.sound.background_music()
            self.overlay = None
            self.state = "HOME"

# mengatur tindakan pemain setelah menyelesaikan mini game
    def _handle_minigame_result_event(self, event, pos):
        if self.btn_mg_primary.handle_event(event, pos):
            self.sound.button_click()
            if self.minigame_source == "boss":
                self.minigame_source = "transition"
                self.overlay = None
                self.state = "PLAY"
                if not self.has_any_valid_move():
                    self.sound.game_over()
                    self.overlay = "GAME_OVER"
            elif self.last_minigame_won:
                self.start_level(min(TOTAL_LEVELS, self.current_level + 1))
            else:
                self.start_transition_minigame()
        elif self.btn_mg_menu.handle_event(event, pos):
            self.sound.button_click()
            self.minigame_source = "transition"
            self.sound.background_music()
            self.overlay = None
            self.state = "LEVEL_SELECT"

# LAYOUT & RENDERING KE KANVAS LOGIKA
# menentukan posisi dan ukuran tombol pilihan background pada menu utama
    @staticmethod
    def _home_bg_pill_rect(idx):
        w, h, gap = 82, 34, 8
        start_x = (LEBAR_PAPAN - (len(THEME_ORDER) * w + (len(THEME_ORDER) - 1) * gap)) // 2
        return pygame.Rect(start_x + idx * (w + gap), 592, w, h)

# menggambar halaman utama BoomSquare
    def draw_home(self):
        self.home_world.draw(self.canvas)
        th = THEMES[self.home_bg_theme]
        cx = LEBAR_PAPAN // 2

        bob = math.sin(pygame.time.get_ticks() * 0.003) * 4
        logo_rect = self.home_logo_surface.get_rect(center=(cx, int(134 + bob)))
        shadow_s = pygame.Surface((logo_rect.w + 8, logo_rect.h + 8), pygame.SRCALPHA)
        draw_rect_safe(shadow_s, (15, 12, 28, 70), shadow_s.get_rect(), border_radius=24)
        self.canvas.blit(shadow_s, (logo_rect.x - 4, logo_rect.y + 4))
        self.canvas.blit(self.home_logo_surface, logo_rect.topleft)

        self.btn_play.draw(self.canvas)
        self.btn_setting.draw(self.canvas)
        self.btn_exit.draw(self.canvas)

        panel = pygame.Rect(14, 548, LEBAR_PAPAN - 28, 92)
        ps = pygame.Surface((panel.w, panel.h), pygame.SRCALPHA)
        draw_rect_safe(
            ps,
            (20, 18, 35, 165) if is_dark(th["background"]) else (255, 255, 255, 175),
            pygame.Rect(0, 0, panel.w, panel.h),
            border_radius=16,
        )
        self.canvas.blit(ps, panel.topleft)

        lbl = self.font_sm.render("BACKGROUND MAP", True, th["text"])
        self.canvas.blit(lbl, lbl.get_rect(center=(cx, 569)))

        for idx, name in enumerate(THEME_ORDER):
            pill = self._home_bg_pill_rect(idx)
            unlocked = name in self.unlocked_bgs
            col = THEMES[name]["block"] if unlocked else (130, 130, 140)
            draw_rect_safe(self.canvas, col, pill, border_radius=10)
            if name == self.home_bg_theme:
                draw_rect_safe(self.canvas, WHITE, pill.inflate(4, 4), width=3, border_radius=12)
            txt = self.font_xs.render(name, True, WHITE)
            self.canvas.blit(txt, txt.get_rect(center=pill.center))

        warna_rekor = WHITE if is_dark(th["background"]) else th["text"]
        rekor = self.font_sm.render(f"Skor tertinggi: {self.highscore}", True, warna_rekor)
        self.canvas.blit(rekor, rekor.get_rect(center=(cx, 658)))

# menampilkan halaman pemilihan level
    def draw_level_select(self):
        th = THEMES[self.home_bg_theme]
        self.canvas.fill(th["background"])

        self.btn_lvl_back.draw(self.canvas)
        hdr = self.font_h1.render("PILIH LEVEL", True, th["text"])
        hdr_r = hdr.get_rect(center=(LEBAR_PAPAN // 2 + 18, 42))
        self.canvas.blit(self.header_logo_surface, (hdr_r.left - 42, hdr_r.centery - 17))
        self.canvas.blit(hdr, hdr_r)

        mouse_pos = self.to_logical(pygame.mouse.get_pos())
        for map_idx, map_name in enumerate(THEME_ORDER):
            m_th = THEMES[map_name]
            badge = f"MAP {map_idx + 1}: {map_name.upper()}"
            self.canvas.blit(self.font_sm.render(badge, True, m_th["block"]), (30, 82 + map_idx * 106))

            for offset in range(LEVELS_PER_MAP):
                lvl = map_idx * LEVELS_PER_MAP + offset + 1
                rect = self.level_rects[lvl - 1]
                unlocked = lvl <= self.max_unlocked_level
                hovered = rect.collidepoint(mouse_pos) and unlocked
                draw_r = rect.move(0, -2) if hovered else rect

                bg_col = tint(m_th["empty"], 15 if hovered else 0) if unlocked else (175, 175, 185)
                bd_col = m_th["block"] if unlocked else (120, 120, 130)
                tx_col = m_th["text"] if unlocked else (85, 85, 95)

                draw_rect_safe(self.canvas, tint(bg_col, -25), rect.move(0, 4), border_radius=14)
                draw_rect_safe(self.canvas, bg_col, draw_r, border_radius=14)
                draw_rect_safe(self.canvas, bd_col, draw_r, width=3, border_radius=14)

                lvl_title = f"Level {lvl} (BOSS)" if lvl == TOTAL_LEVELS else f"Level {lvl}"
                self.canvas.blit(self.font_h2.render(lvl_title, True, tx_col), (draw_r.x + 16, draw_r.y + 12))
                status = "TERBUKA" if unlocked else "TERKUNCI"
                if lvl < self.max_unlocked_level or map_name in self.completed_maps:
                    status = "SELESAI"
                mv_lim = LEVEL_MOVES.get(lvl, 25)
                self.canvas.blit(
                    self.font_xs.render(f"{status} • {mv_lim} Langkah", True, bd_col if unlocked else tx_col),
                    (draw_r.x + 16, draw_r.y + 40),
                )

                best_stars = self.level_stars.get(lvl, 0)
                if unlocked and best_stars > 0:
                    for s_idx in range(3):
                        self._draw_star(
                            self.canvas,
                            draw_r.right - 78 + s_idx * 15,
                            draw_r.y + 18,
                            6.5,
                            3.0,
                            filled=(s_idx < best_stars),
                        )

                cx_i, cy_i = draw_r.right - 26, draw_r.centery + (6 if (unlocked and best_stars > 0) else 0)
                if unlocked:
                    pygame.draw.circle(self.canvas, m_th["block"], (cx_i, cy_i), 13)
                    pygame.draw.polygon(self.canvas, WHITE, [(cx_i - 4, cy_i - 6), (cx_i - 4, cy_i + 6), (cx_i + 6, cy_i)])
                else:
                    pygame.draw.arc(self.canvas, (95, 95, 105), pygame.Rect(cx_i - 7, cy_i - 14, 14, 14), 0, math.pi, 3)
                    draw_rect_safe(self.canvas, (95, 95, 105), pygame.Rect(cx_i - 9, cy_i - 6, 18, 14), border_radius=3)

    @staticmethod
    def _draw_star(surf, cx, cy, outer_r, inner_r, filled=True): # menggambar ikon bintang
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * (math.pi / 5)
            r = outer_r if i % 2 == 0 else inner_r
            pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
        fill_col = (255, 215, 55) if filled else (70, 74, 96)
        edge_col = (255, 248, 180) if filled else (120, 125, 150)
        pygame.draw.polygon(surf, fill_col, pts)
        pygame.draw.polygon(surf, edge_col, pts, 2)

    def _draw_block_cell(self, surf, rect, color, alpha=255): # menggambar satu kotak balok pada papan permainan
        if alpha < 255:
            s = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
            draw_rect_safe(s, (*color, alpha), pygame.Rect(0, 0, rect.w, rect.h), border_radius=7)
            draw_rect_safe(s, (*tint(color, 45), alpha), pygame.Rect(4, 4, max(2, rect.w - 8), max(2, rect.h - 8)), border_radius=4)
            surf.blit(s, rect.topleft)
        else:
            draw_rect_safe(surf, tint(color, -35), rect.move(0, 2), border_radius=7)
            draw_rect_safe(surf, color, rect, border_radius=7)
            draw_rect_safe(surf, tint(color, 38), rect.inflate(-10, -10), border_radius=4)

    def _draw_bomb_icon(self, surf, center, radius): # menggambar ikon bom
        cx, cy = int(center[0]), int(center[1])
        pygame.draw.circle(surf, (35, 30, 42), (cx, cy + 2), radius)
        pygame.draw.circle(surf, (255, 110, 45), (cx, cy + 2), radius, 3)
        pygame.draw.circle(surf, (85, 80, 100), (cx - radius // 3, cy - radius // 4), max(3, radius // 5))
        pygame.draw.line(surf, (220, 180, 120), (cx + radius // 3, cy - radius + 4), (cx + radius // 2 + 5, cy - radius - 5), 3)
        spark_r = 5 if (pygame.time.get_ticks() // 140) % 2 == 0 else 3
        pygame.draw.circle(surf, (255, 225, 80), (cx + radius // 2 + 6, cy - radius - 6), spark_r)
        lbl = self.font_xs.render("BOM", True, (255, 235, 120))
        surf.blit(lbl, lbl.get_rect(center=(cx, cy + 2)))

    def _draw_boss_hud(self): # Tampilan informasi Boss
        """Gambar HUD Boss di bagian atas agar tetap terbaca jelas bahkan saat Eclipse Blindness aktif."""
        th = THEMES[self._active_play_theme()]
        self.boss.gambar(self.canvas, 14, 10, 396, 28)
        self.btn_pause.draw(self.canvas)

        if self.combo > 1:
            self.canvas.blit(self.font_xs.render(f"Combo x{self.combo}", True, GOLD), (22, 68))

        langkah_str = "∞" if self.god_mode else f"{self.moves_left}/{self.moves_max}"
        stats_str = f"Langkah: {langkah_str}  •  Permata: {self.permata_terkumpul}  •  Skor: {self.level_score}"
        self.canvas.blit(self.font_xs.render(stats_str, True, WHITE), (22, 92))

    def draw_blindness_overlay(self, mouse_pos): # menghasilkan efek kegelapan atau Eclipse Blindness ketika pemain menghadapi Boss
        """Render kegelapan Eclipse Blindness dengan lubang senter mengikuti kursor / balok yang di-drag."""
        if self.blind_alpha_mult <= 0.01 or self.overlay is not None or self.boss_defeat_timer > 0:
            return

        cur_x, cur_y = self.drag_pos if self.dragging_slot is not None else mouse_pos
        t_now = pygame.time.get_ticks() / 1000.0
        flicker_x = int(math.sin(t_now * 23.0) * 2)
        flicker_y = int(math.cos(t_now * 19.0) * 2)

        mask = self.darkness_enraged if self.boss.enraged else self.darkness_normal
        blit_x = int(cur_x + flicker_x) - LEBAR_PAPAN
        blit_y = int(cur_y + flicker_y) - TINGGI_LAYAR

        if self.blind_alpha_mult >= 0.98:
            self.canvas.blit(mask, (blit_x, blit_y))
        else:
            temp = mask.copy()
            temp.set_alpha(int(255 * self.blind_alpha_mult))
            self.canvas.blit(temp, (blit_x, blit_y))

        ring_r = LIGHT_RADIUS_ENRAGED if self.boss.enraged else LIGHT_RADIUS_NORMAL
        ring_col = (150, 40, 65) if self.boss.enraged else (75, 105, 145)
        pygame.draw.circle(self.canvas, ring_col, (int(cur_x + flicker_x), int(cur_y + flicker_y)), ring_r, width=1)

    def draw_play(self): # mengatur seluruh tampilan ketika pemain sedang bermain
        active_theme = self._active_play_theme()
        th = THEMES[active_theme]
        level_map = get_theme_for_level(self.current_level)
        palette = {1: th["block"], 2: th["block_2"], 3: th["block_3"], -1: th["obstacle"]}

        self.play_world.boss_enraged = self.boss_active and self.boss.enraged
        self.play_world.draw(self.canvas)

        if not self.boss_active:
            self.canvas.blit(self.font_h2.render(f"Lv.{self.current_level}  •  {level_map}", True, th["text"]), (14, 6))

            bar_rect = pygame.Rect(14, 30, 250, 16)
            draw_rect_safe(self.canvas, tint(th["empty"], -25), bar_rect, border_radius=8)
            prog = min(1.0, self.level_score / max(1, self.level_target))
            if prog > 0:
                draw_rect_safe(self.canvas, th["block"], (bar_rect.x, bar_rect.y, max(10, int(bar_rect.w * prog)), bar_rect.h), border_radius=8)
            score_txt = self.font_xs.render(f"{self.level_score} / {self.level_target}", True, WHITE if prog > 0.45 else th["text"])
            self.canvas.blit(score_txt, score_txt.get_rect(center=bar_rect.center))

            hud_pill = pygame.Rect(14, 52, 248, 24)
            pill_bg = (190, 42, 60) if (self.moves_left <= 5 and not self.god_mode) else (35, 28, 52)
            draw_rect_safe(self.canvas, pill_bg, hud_pill, border_radius=10)
            draw_rect_safe(self.canvas, (255, 220, 120) if (self.moves_left <= 5 and not self.god_mode) else th["block"], hud_pill, width=1, border_radius=10)
            langkah_str = "∞" if self.god_mode else f"{self.moves_left}/{self.moves_max}"
            hud_stats = self.font_xs.render(
                f"Langkah: {langkah_str}   •   Permata: {self.permata_terkumpul}",
                True,
                WHITE,
            )
            self.canvas.blit(hud_stats, hud_stats.get_rect(center=hud_pill.center))
            self.btn_pause.draw(self.canvas)

        # Papan 8x8
        bx, by, cell = self._board_metrics()
        board_px = cell * JUMLAH
        frame = pygame.Rect(bx - 6, by - 6, board_px + 12, board_px + 12)
        draw_rect_safe(self.canvas, tint(th["empty"], -22), frame, border_radius=14)
        draw_rect_safe(self.canvas, CRIMSON if (self.boss_active and self.boss.enraged) else th["obstacle"], frame, width=2, border_radius=14)

        ghost_cells = set()
        bomb_zone = set()
        preview_rows, preview_cols = set(), set()
        drag_valid = False
        drag_piece = self.tray[self.dragging_slot] if self.dragging_slot is not None else None
        if drag_piece is not None:
            target = self._drag_target_grid(drag_piece, self.drag_pos)
            if target is not None and self.can_place_piece(drag_piece, target[0], target[1]):
                drag_valid = True
                if drag_piece.get("bom"):
                    tr, tc = target
                    bomb_zone = {
                        (tr + dr, tc + dc)
                        for dr in (-1, 0, 1)
                        for dc in (-1, 0, 1)
                        if 0 <= tr + dr < JUMLAH and 0 <= tc + dc < JUMLAH
                    }
                else:
                    ghost_cells = {(target[0] + dy, target[1] + dx) for dx, dy in drag_piece["cells"]}
                    preview_rows, preview_cols = self._preview_clear_lines(drag_piece, target[0], target[1])

        for r in range(JUMLAH):
            for c in range(JUMLAH):
                val = self.board[r][c]
                cr = pygame.Rect(bx + c * cell + 2, by + r * cell + 2, cell - 4, cell - 4)
                will_clear = r in preview_rows or c in preview_cols
                in_bomb = (r, c) in bomb_zone

                if val == 0:
                    base_col = tint(th["empty"], 25) if will_clear else th["empty"]
                    draw_rect_safe(self.canvas, base_col, cr, border_radius=7)
                    if (r, c) in ghost_cells:
                        g_col = palette[drag_piece["color_idx"]]
                        self._draw_block_cell(self.canvas, cr, g_col, alpha=145)
                        draw_rect_safe(self.canvas, WHITE, cr, width=2, border_radius=7)
                elif val == -1:
                    # Batu Rintangan Boss (dapat dihancurkan dengan clear baris/kolom di sebelahnya)
                    stone_col = (94, 98, 120) if not will_clear else tint((94, 98, 120), 35)
                    draw_rect_safe(self.canvas, stone_col, cr, border_radius=7)
                    draw_rect_safe(self.canvas, (152, 158, 185), cr, width=2, border_radius=7)
                    pygame.draw.line(self.canvas, (45, 48, 64), (cr.left + 9, cr.top + 9), (cr.right - 9, cr.bottom - 9), 3)
                    pygame.draw.line(self.canvas, (45, 48, 64), (cr.right - 9, cr.top + 9), (cr.left + 9, cr.bottom - 9), 3)
                else:
                    col = palette[val]
                    if will_clear:
                        col = tint(col, 42)
                    self._draw_block_cell(self.canvas, cr, col)
                    if will_clear:
                        draw_rect_safe(self.canvas, (255, 245, 160), cr, width=2, border_radius=7)

                if in_bomb:
                    bs = pygame.Surface((cr.w, cr.h), pygame.SRCALPHA)
                    draw_rect_safe(bs, (255, 80, 45, 125), pygame.Rect(0, 0, cr.w, cr.h), border_radius=7)
                    self.canvas.blit(bs, cr.topleft)
                    draw_rect_safe(self.canvas, (255, 225, 110), cr, width=2, border_radius=7)

                if (r, c) in self.gems:
                    gx, gy = cr.center
                    rg = max(7, cell // 4)
                    pts = [(gx, gy - rg), (gx + rg, gy), (gx, gy + rg), (gx - rg, gy)]
                    pygame.draw.polygon(self.canvas, (70, 235, 255), pts)
                    pygame.draw.polygon(self.canvas, WHITE, pts, 2)
                    pygame.draw.circle(self.canvas, WHITE, (gx - 2, gy - 3), 2)

        # Area Tray 3 Balok Drag & Drop
        tray_y = 514
        tray_col = tint(th["background"], 12 if is_dark(th["background"]) else -12)
        pygame.draw.rect(self.canvas, tray_col, (0, tray_y, LEBAR_PAPAN, TINGGI_LAYAR - tray_y))
        pygame.draw.line(self.canvas, th["obstacle"], (0, tray_y), (LEBAR_PAPAN, tray_y), 2)

        mouse_pos = self.to_logical(pygame.mouse.get_pos())
        for i in range(3):
            slot_rect = self._tray_slot_rect(i)
            hovered = (
                self.dragging_slot is None
                and self.overlay is None
                and self.boss_defeat_timer <= 0
                and self.tray[i] is not None
                and slot_rect.collidepoint(mouse_pos)
            )
            slot_bg = tint(th["empty"], 14 if hovered else 0)
            draw_rect_safe(self.canvas, slot_bg, slot_rect, border_radius=14)
            if i == self.selected_slot:
                draw_rect_safe(self.canvas, th["text"], slot_rect, width=3, border_radius=14)
            elif hovered:
                draw_rect_safe(self.canvas, th["block"], slot_rect, width=2, border_radius=14)

            piece = self.tray[i]
            if piece is not None and i != self.dragging_slot:
                if piece.get("bom"):
                    self._draw_bomb_icon(self.canvas, slot_rect.center, 24)
                else:
                    p_col = palette[piece["color_idx"]]
                    fit = self.piece_fits_anywhere(piece)
                    mini = min(26, int(min((slot_rect.w - 22) / piece["w"], (slot_rect.h - 22) / piece["h"])))
                    pw, ph = piece["w"] * mini, piece["h"] * mini
                    ox = slot_rect.centerx - pw // 2
                    oy = slot_rect.centery - ph // 2
                    for dx, dy in piece["cells"]:
                        r_cell = pygame.Rect(ox + dx * mini + 1, oy + dy * mini + 1, mini - 2, mini - 2)
                        self._draw_block_cell(self.canvas, r_cell, p_col if fit else (140, 140, 150), alpha=255 if fit else 150)

        # Gambar balok yang sedang di-drag di atas papan & tray
        if drag_piece is not None:
            mx, my = self.drag_pos
            if drag_piece.get("bom"):
                self._draw_bomb_icon(self.canvas, (int(mx), int(my)), cell // 2 - 2)
            else:
                p_col = palette[drag_piece["color_idx"]]
                ox = mx - (drag_piece["w"] * cell) / 2.0
                oy = my - (drag_piece["h"] * cell) / 2.0
                alpha = 235 if drag_valid else 205
                for dx, dy in drag_piece["cells"]:
                    cr = pygame.Rect(int(ox + dx * cell + 2), int(oy + dy * cell + 2), cell - 4, cell - 4)
                    self._draw_block_cell(self.canvas, cr, p_col, alpha=alpha)

        # Eclipse Blindness Overlay (menutupi papan & tray kecuali di area senter kursor)
        if self.boss_active:
            self.draw_blindness_overlay(mouse_pos)
            self._draw_boss_hud()

        # Partikel pecahan balok papan & popup teks selalu di atas kegelapan agar terbaca jelas
        for p in self.board_particles:
            ratio = max(0.0, p["life"] / p["max_life"])
            pygame.draw.circle(self.canvas, p["color"], (int(p["x"]), int(p["y"])), max(1, int(p["r"] * ratio)))

        for pop in self.score_popups:
            fnt = self.font_h2 if pop.get("big") else self.font_sm
            col_pop = pop.get("color", (255, 240, 120))
            t_pop = fnt.render(pop["text"], True, col_pop)
            sh_pop = fnt.render(pop["text"], True, BLACK)
            self.canvas.blit(sh_pop, sh_pop.get_rect(center=(int(pop["x"]) + 2, int(pop["y"]) + 2)))
            self.canvas.blit(t_pop, t_pop.get_rect(center=(int(pop["x"]), int(pop["y"]))))

    def draw_overlay(self): # mengatur tampilan informasi dan menu tambahan sesuai kondisi permainan
        if not self.overlay:
            return
        dim = pygame.Surface((LEBAR_PAPAN, TINGGI_LAYAR), pygame.SRCALPHA)
        dim.fill((10, 10, 20, 180))
        self.canvas.blit(dim, (0, 0))

        card = pygame.Rect(52, 140, LEBAR_PAPAN - 104, 415)
        draw_rect_safe(self.canvas, (36, 38, 56), card, border_radius=20)
        draw_rect_safe(self.canvas, (110, 115, 150), card, width=2, border_radius=20)
        cx = LEBAR_PAPAN // 2

        if self.overlay == "DEV_MODE":
            t = self.font_h1.render("DEVELOPER MODE", True, (130, 245, 185))
            self.canvas.blit(t, t.get_rect(center=(cx, 172)))
            self.btn_dev_unlock.draw(self.canvas)
            self.btn_dev_lava.draw(self.canvas)
            self.btn_dev_boss.draw(self.canvas)
            self.btn_dev_god.draw(self.canvas)
            self.btn_dev_bomb.draw(self.canvas)
            self.btn_dev_clear_obs.draw(self.canvas)
            self.btn_dev_boss_dmg.draw(self.canvas)
            self.btn_dev_boss_rage.draw(self.canvas)
            self.btn_dev_win.draw(self.canvas)
            self.btn_dev_close.draw(self.canvas)

        elif self.overlay == "SETTINGS":
            t = self.font_h1.render("SETTINGS", True, WHITE)
            self.canvas.blit(t, t.get_rect(center=(cx, 178)))
            self.canvas.blit(self.font_sm.render(f"Volume Musik: {int(self.slider_music.value * 100)}%", True, WHITE), (115, 220))
            self.canvas.blit(self.font_sm.render(f"Volume SFX: {int(self.slider_sfx.value * 100)}%", True, WHITE), (115, 294))
            self.slider_music.draw(self.canvas)
            self.slider_sfx.draw(self.canvas)
            self.btn_mute.draw(self.canvas)
            self.btn_close_overlay.draw(self.canvas)

        elif self.overlay == "PAUSE":
            t = self.font_h1.render("GAME PAUSED", True, WHITE)
            self.canvas.blit(t, t.get_rect(center=(cx, 178)))
            self.btn_resume.draw(self.canvas)
            self.btn_restart.draw(self.canvas)
            self.btn_pause_set.draw(self.canvas)
            self.btn_to_levels.draw(self.canvas)
            self.btn_to_home.draw(self.canvas)

        elif self.overlay == "LEVEL_CLEAR":
            map_now = get_theme_for_level(self.current_level)
            if has_map_transition_after(self.current_level):
                title_str = f"MAP {map_now.upper()} SELESAI!"
            elif self.current_level == TOTAL_LEVELS:
                title_str = "BOSS KALAH!"
            else:
                title_str = f"LEVEL {self.current_level} SELESAI!"

            t = self.font_h1.render(title_str, True, (255, 225, 110))
            self.canvas.blit(t, t.get_rect(center=(cx, 178)))

            for idx_s in range(3):
                sx = cx + (idx_s - 1) * 48
                sy = 218 if idx_s != 1 else 213
                rad = 18 if idx_s != 1 else 21
                self._draw_star(self.canvas, sx, sy, rad, rad * 0.45, filled=(idx_s < self.last_level_stars))

            star_lbl = self.font_xs.render(
                f"Sisa Langkah: {self.moves_left}",
                True,
                (255, 230, 130),
            )
            self.canvas.blit(star_lbl, star_lbl.get_rect(center=(cx, 248)))

            if has_map_transition_after(self.current_level):
                pair = get_transition_pair(self.current_level)
                info = TRANSITION_MINIGAME_INFO.get(pair, {"title": "Minigame"})
                t1 = self.font_h2.render(f"{pair[0]} -> {pair[1]}", True, WHITE)
                self.canvas.blit(t1, t1.get_rect(center=(cx, 282)))
                t2 = self.font_sm.render(info["title"], True, (130, 235, 255))
                self.canvas.blit(t2, t2.get_rect(center=(cx, 312)))
            elif self.current_level == TOTAL_LEVELS:
                t1 = self.font_h2.render(f"Skor: {self.total_score}  •  Permata: {self.permata_terkumpul}", True, WHITE)
                self.canvas.blit(t1, t1.get_rect(center=(cx, 294)))
            else:
                t2 = self.font_h2.render(f"Skor Level: {self.level_score}", True, (130, 245, 175))
                self.canvas.blit(t2, t2.get_rect(center=(cx, 296)))

            self.btn_clear_primary.draw(self.canvas)
            self.btn_clear_menu.draw(self.canvas)

        elif self.overlay == "GAME_OVER":
            t = self.font_h1.render("GAME OVER", True, (255, 115, 115))
            self.canvas.blit(t, t.get_rect(center=(cx, 192)))
            reason = self.game_over_reason or "Tidak ada ruang tersisa untuk balok!"
            t1 = self.font_sm.render(reason, True, WHITE)
            self.canvas.blit(t1, t1.get_rect(center=(cx, 236)))
            if self.boss_active:
                status_txt = f"HP Boss: {self.boss.hp}/{self.boss.hp_maks} • Skor: {self.level_score}"
            else:
                status_txt = f"Skor: {self.level_score}/{self.level_target} • Permata: {self.permata_terkumpul}"
            t2 = self.font_h2.render(status_txt, True, (255, 220, 120))
            self.canvas.blit(t2, t2.get_rect(center=(cx, 272)))
            self.btn_retry_lvl.draw(self.canvas)
            self.btn_over_levels.draw(self.canvas)
            self.btn_over_home.draw(self.canvas)

        elif self.overlay == "MINIGAME_RESULT":
            if self.minigame_source == "boss":
                if self.last_minigame_won:
                    t = self.font_h1.render("SKILL BOSS DITANGKIS!", True, (130, 245, 175))
                    self.canvas.blit(t, t.get_rect(center=(cx, 198)))
                    t1 = self.font_sm.render("Hadiah: Balok Bom 3x3", True, WHITE)
                    self.canvas.blit(t1, t1.get_rect(center=(cx, 248)))
                else:
                    t = self.font_h1.render("SERANGAN BOSS KENA!", True, (255, 120, 120))
                    self.canvas.blit(t, t.get_rect(center=(cx, 198)))
                    t1 = self.font_sm.render("Penalti: +2 Batu Rintangan", True, WHITE)
                    self.canvas.blit(t1, t1.get_rect(center=(cx, 248)))
                t2 = self.font_h2.render(
                    f"Benar: {self.last_minigame_correct} / {self.last_minigame_target}",
                    True, (255, 225, 120),
                )
                self.canvas.blit(t2, t2.get_rect(center=(cx, 288)))
            elif self.last_minigame_won:
                next_map = get_theme_for_level(min(TOTAL_LEVELS, self.current_level + 1))
                t = self.font_h1.render("MINIGAME BERHASIL!", True, (130, 245, 175))
                self.canvas.blit(t, t.get_rect(center=(cx, 198)))
                t1 = self.font_h2.render(f"Map {next_map} Terbuka!", True, WHITE)
                self.canvas.blit(t1, t1.get_rect(center=(cx, 248)))
                score_prefix = (
                    "Jawaban Benar" if self.last_minigame_kind == "matematika"
                    else ("Pasangan Cocok" if self.last_minigame_kind.startswith("memory") else "Level Selesai")
                )
                t2 = self.font_sm.render(
                    f"{score_prefix}: {self.last_minigame_correct} / {self.last_minigame_target}",
                    True, (255, 225, 120),
                )
                self.canvas.blit(t2, t2.get_rect(center=(cx, 288)))
            else:
                fail_title = "WAKTU HABIS!" if self.last_minigame_kind == "matematika" else "MINIGAME GAGAL!"
                t = self.font_h1.render(fail_title, True, (255, 120, 120))
                self.canvas.blit(t, t.get_rect(center=(cx, 198)))
                score_prefix = (
                    "Benar" if self.last_minigame_kind == "matematika"
                    else ("Cocok" if self.last_minigame_kind.startswith("memory") else "Level")
                )
                t2 = self.font_h2.render(
                    f"{score_prefix}: {self.last_minigame_correct} / {self.last_minigame_target}",
                    True, (255, 225, 120),
                )
                self.canvas.blit(t2, t2.get_rect(center=(cx, 288)))

            self.btn_mg_primary.draw(self.canvas)
            self.btn_mg_menu.draw(self.canvas)

    def draw_toast_and_ripples(self): # menggambar dua efek visual
        for rp in self.click_ripples:
            alpha = int(max(0, min(255, (rp["life"] / 0.25) * 180)))
            r = int(rp["r"])
            if r > 1:
                s = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(s, (255, 255, 255, alpha), (r + 2, r + 2), r, 2)
                self.canvas.blit(s, (int(rp["x"] - r - 2), int(rp["y"] - r - 2)))

        if self.toast_timer > 0 and self.toast_text and self.state != "PLAY":
            t = self.font_xs.render(self.toast_text, True, WHITE)
            box = t.get_rect(center=(LEBAR_PAPAN // 2, 654)).inflate(22, 12)
            draw_rect_safe(self.canvas, (25, 28, 42), box, border_radius=12)
            draw_rect_safe(self.canvas, (255, 215, 100), box, width=2, border_radius=12)
            self.canvas.blit(t, t.get_rect(center=box.center))

    def present(self): # menampilkan hasil gambar dari canvas ke jendela aplikasi
        if self.state == "MINIGAME":
            bg_fill = (30, 18, 48)
        else:
            active_bg = THEMES[self._active_play_theme() if self.state == "PLAY" else self.home_bg_theme]["background"]
            bg_fill = tint(active_bg, -35)

        self.window = pygame.display.get_surface() or self.window
        self.window.fill(bg_fill)

        shake_x = shake_y = 0
        if self.shake_timer > 0 and self.state == "PLAY":
            shake_x = random.randint(-self.shake_intensity, self.shake_intensity)
            shake_y = random.randint(-self.shake_intensity, self.shake_intensity)

        _, ox, oy, sw, sh = self._viewport()
        if (sw, sh) == (LEBAR_PAPAN, TINGGI_LAYAR):
            self.window.blit(self.canvas, (ox + shake_x, oy + shake_y))
        else:
            try:
                scaled = pygame.transform.smoothscale(self.canvas, (sw, sh))
            except Exception:
                scaled = pygame.transform.scale(self.canvas, (sw, sh))
            self.window.blit(scaled, (ox + shake_x, oy + shake_y))
        pygame.display.flip()

    def run(self): # pusat jalannya aplikasi BoomSquare
        while self.running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            mouse_pos = self.to_logical(pygame.mouse.get_pos())

            self.handle_events(dt)

            if self.toast_timer > 0:
                self.toast_timer = max(0.0, self.toast_timer - dt)
            if self.shake_timer > 0:
                self.shake_timer = max(0.0, self.shake_timer - dt)

            for rp in self.click_ripples[:]:
                rp["life"] -= dt
                rp["r"] += 110 * dt
                if rp["life"] <= 0:
                    self.click_ripples.remove(rp)

            for p in self.board_particles[:]:
                p["life"] -= dt
                if p["life"] <= 0:
                    self.board_particles.remove(p)
                else:
                    p["x"] += p["vx"] * dt
                    p["y"] += p["vy"] * dt

            for pop in self.score_popups[:]:
                pop["life"] -= dt
                pop["y"] -= 36 * dt
                if pop["life"] <= 0:
                    self.score_popups.remove(pop)

            if self.overlay is None:
                if self.state == "HOME":
                    self.home_world.update(dt, mouse_pos)
                elif self.state == "PLAY":
                    self.play_world.update(dt, mouse_pos)
                    if self.boss_active:
                        self.boss.update(dt)

                        # Update timer & smooth fade Eclipse Blindness
                        if self.blind_turns_left > 0:
                            self.blind_timer -= dt
                            if self.blind_timer <= 0:
                                self.blind_turns_left = 0
                                self.blind_timer = 0.0

                        target_blind = 1.0 if self.blind_turns_left > 0 else 0.0
                        fade_speed = 6.5 if target_blind > self.blind_alpha_mult else 4.0
                        self.blind_alpha_mult += (target_blind - self.blind_alpha_mult) * min(1.0, dt * fade_speed)

                    if self.boss_active and self.boss_defeat_timer > 0:
                        self.boss_defeat_timer = max(0.0, self.boss_defeat_timer - dt)
                        if self.boss_defeat_timer > 1.55:
                            self.play_world.boss_explode_progress = min(
                                1.0, (2.25 - self.boss_defeat_timer) / 0.70
                            )
                            self.boss_spark_accum += dt
                            if self.boss_spark_accum >= 0.12:
                                self.boss_spark_accum = 0.0
                                bx_c, by_c, _ = self.play_world._creature_anchor()
                                self.play_world.waves.append({
                                    "x": bx_c + random.uniform(-16, 16),
                                    "y": by_c + random.uniform(-10, 10),
                                    "r": 6,
                                    "max_r": 64,
                                    "color": (255, 220, 120),
                                    "life": 0.35,
                                })
                                self.extra_sfx.play("pop")
                        elif not self.boss_exploded_done:
                            self.boss_exploded_done = True
                            self.sound.block_cleared()
                            self.play_world.trigger_boss_explosion()
                        elif self.boss_defeat_timer <= 0.0:
                            self.complete_current_level()
                    elif self.boss_active and self.boss_aura_queue > 0:
                        self.boss_aura_cooldown -= dt
                        if self.boss_aura_cooldown <= 0.0:
                            self._emit_boss_damage_aura()
                            self.boss_aura_queue -= 1
                            self.boss_aura_cooldown = 0.32
                elif self.state == "MINIGAME" and self.active_minigame is not None:
                    self.active_minigame.update()
                    if self.active_minigame.selesai:
                        self._finish_minigame()

            if self.state == "HOME":
                self.draw_home()
            elif self.state == "LEVEL_SELECT":
                self.draw_level_select()
            elif self.state == "PLAY":
                self.draw_play()
            elif self.state == "MINIGAME":
                if self.active_minigame is not None:
                    if hasattr(self.active_minigame, "set_cursor_pos"):
                        self.active_minigame.set_cursor_pos(mouse_pos)
                    self.active_minigame.gambar(self.canvas)
                else:
                    self.canvas.fill((45, 30, 70))

            self.draw_overlay()
            self.draw_toast_and_ripples()
            self.present()

        self.simpan_progres()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    try:
        app = BoomSquareGUI()
        app.run()
    except Exception:
        import traceback
        traceback.print_exc()
        input("\nTerjadi error di atas. Tekan Enter untuk menutup...")
