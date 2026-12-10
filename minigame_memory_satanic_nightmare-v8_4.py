#!/usr/bin/env python3
"""
================================================================================
  MINIGAME 3B (v8.4 UNIVERSAL): MEMORY CARD — NIGHTMARE ABYSS (HP & DESKTOP)
  Versi Universal Responsif untuk Semua Device (HP Portrait/Landscape, Tablet, PC):
  1. Kontrol Dual Input Touchscreen HP + Mouse PC:
     - Di HP (Layarsentuh): Geser / seret jari (<B1-Motion>) untuk menyapu obor
       cahaya di tengah kegelapan tanpa membuka kartu secara tidak sengaja, lalu
       Tap (<ButtonRelease-1>) untuk menyorot & membuka kartu pilihan!
     - Di PC / Laptop: Gerakkan kursor mouse atau klik langsung seperti biasa.
  2. Adaptive Grid Otomatis:
     - Layar HP Portrait (tinggi > lebar): otomatis 4 Kolom x 5 Baris (4x5)
       agar kartu tetap besar & mudah dijangkau jempol.
     - Layar Landscape / Tablet / PC (lebar >= tinggi): 5 Kolom x 4 Baris (5x4).
  3. Radius Obor Dinamis: Ukuran lingkaran cahaya otomatis mengikuti skala kartu
     di layar HP maupun monitor desktop sehingga 1 kartu penuh selalu terlihat jelas.
  4. Koleksi 36 Simbol Satanic & Goetic (ALL_SATANIC_SIGILS) dengan sistem
     Anti-Repeat Bag + Riwayat Persisten Lintas-Game/Sesi (~/.nightmare_abyss_sigil_history.json),
     sehingga setiap kali mulai main (baik klik Main Lagi, buka dari menu game utama,
     maupun jalankan ulang file) 10 simbol di kartu selalu berganti-ganti!

  Cara pakai jika disambung ke game lain:
      from minigame_memory_satanic_nightmare_v8_4 import MemorySatanicNightmareFrame, start_game
      frame = MemorySatanicNightmareFrame(parent_frame, on_back=..., on_game_over=...)
      frame.pack(fill="both", expand=True)
================================================================================
"""

import json
import math
import os
import random
import time
import tkinter as tk


# ==============================================================================
# PALET WARNA & KONSTANTA GAME (MODE NIGHTMARE UNIVERSAL)
# ==============================================================================
BG_ABYSS = "#050207"
BG_PANEL = "#10050C"
BG_CARD_BACK = "#1C0C17"
BG_CARD_FACE = "#240D19"
BG_CARD_MATCHED = "#0F1F18"
BORDER_DARK = "#4A1525"
PITCH_BLACK = "#020104"

TEXT_PRIMARY = "#FEF2F2"
TEXT_SECONDARY = "#FCA5A5"

ACCENT_RED = "#EF4444"
ACCENT_CRIMSON = "#991B1B"
ACCENT_ORANGE = "#F97316"
ACCENT_GOLD = "#FACC15"
ACCENT_GREEN = "#10B981"
ACCENT_PURPLE = "#C084FC"

GAME_DURATION = 45.0
PEEK_DURATION = 3.4
SCORE_MULTIPLIER = 1.5
TOTAL_CARDS = 20  # 10 Pasang

SIGIL_HISTORY_PATH = os.path.join(os.path.expanduser("~"), ".nightmare_abyss_sigil_history.json")


# ==============================================================================
# KOLEKSI 36 SIMBOL SATANIC, GOETIC & OKULTISME (ROTASI OTOMATIS TIAP GAME)
# ==============================================================================
ALL_SATANIC_SIGILS = [
    "baphomet",
    "leviathan",
    "lucifer",
    "petrine_cross",
    "beast_666",
    "sigil_of_lilith",
    "goat_hexagram",
    "sigil_astaroth",
    "brimstone_sulfur",
    "sigil_asmodeus",
    "sigil_beelzebub",
    "sigil_belial",
    "sigil_azazel",
    "sigil_paimon",
    "sigil_baal",
    "sigil_stolas",
    "sigil_foras",
    "sigil_valac",
    "sigil_bune",
    "sigil_marbas",
    "sigil_abaddon",
    "eye_of_providence_dark",
    "ouroboros_serpent",
    "pentagram_upright_flame",
    "black_sun_wheel",
    "chaos_star",
    "alchemical_antimony",
    "horned_god_trident",
    "sigil_dantalion",
    "sigil_focalor",
    "sigil_sitri",
    "sigil_andras",
    "sigil_malphas",
    "sigil_vapula",
    "sigil_seere",
    "sigil_gremory",
]


# ==============================================================================
# MANAJER ROTASI SIMBOL LINTAS-GAME & LINTAS-SESI (ANTI-MONOTON)
# ==============================================================================
class SigilDeckRotator:
    """
    Menjamin setiap kali game dimulai (baik ronde berikutnya di dalam frame,
    instansiasi frame baru dari menu utama, maupun menjalankan ulang skrip),
    10 simbol yang dipakai selalu berbeda dari game sebelumnya hingga seluruh
    36 simbol di grimoire terpakai merata.
    """
    _memory_bag = []
    _memory_last_10 = []
    _loaded_from_disk = False

    @classmethod
    def _load_state(cls):
        if cls._loaded_from_disk:
            return
        cls._loaded_from_disk = True
        try:
            if os.path.exists(SIGIL_HISTORY_PATH):
                with open(SIGIL_HISTORY_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                valid_set = set(ALL_SATANIC_SIGILS)
                cls._memory_bag = [s for s in data.get("bag", []) if s in valid_set]
                cls._memory_last_10 = [s for s in data.get("last_10", []) if s in valid_set]
        except Exception:
            cls._memory_bag = []
            cls._memory_last_10 = []

    @classmethod
    def _save_state(cls):
        try:
            with open(SIGIL_HISTORY_PATH, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "bag": cls._memory_bag,
                        "last_10": cls._memory_last_10,
                    },
                    f,
                )
        except Exception:
            pass

    @classmethod
    def draw_10_sigils(cls) -> list:
        cls._load_state()
        last_set = set(cls._memory_last_10)

        # Ambil kandidat dari sisa kantong yang belum dipakai di game tepat sebelumnya
        candidates = [s for s in cls._memory_bag if s not in last_set]

        if len(candidates) >= 10:
            random.shuffle(candidates)
            chosen = candidates[:10]
            for s in chosen:
                cls._memory_bag.remove(s)
        else:
            # Pakai semua sisa kandidat di kantong saat ini, lalu isi ulang kantong baru
            chosen = list(candidates)
            chosen_set = set(chosen)

            # Isi ulang dari simbol yang tidak muncul di game terakhir maupun batch ini
            fresh_pool = [
                s for s in ALL_SATANIC_SIGILS
                if s not in chosen_set and s not in last_set
            ]
            random.shuffle(fresh_pool)
            needed = 10 - len(chosen)
            extra = fresh_pool[:needed]
            chosen.extend(extra)

            # Kantong berikutnya berisi semua simbol yang belum terpilih pada ronde ini
            final_chosen_set = set(chosen)
            new_bag = [s for s in ALL_SATANIC_SIGILS if s not in final_chosen_set]
            random.shuffle(new_bag)
            cls._memory_bag = new_bag

        cls._memory_last_10 = list(chosen)
        cls._save_state()
        return chosen


# ==============================================================================
# HELPER RESPONSIF & BACKGROUND NERAKA RINGAN (OPTIMAL UNTUK CPU HP & PC)
# ==============================================================================
def compute_responsive_layout(board_w: int, board_h: int) -> dict:
    """
    Menghitung tata letak papan, skala vektor, serta radius obor Nightmare
    secara dinamis untuk layar HP portrait, HP landscape, tablet, maupun PC.
    """
    w = max(240, int(board_w))
    h = max(260, int(board_h))
    is_portrait = h > w * 1.04

    cols, rows = (4, 5) if is_portrait else (5, 4)

    pad_x = max(8.0, w * 0.028)
    pad_y = max(8.0, h * 0.028)
    lava_reserve = max(18.0, h * 0.055)

    avail_w = max(160.0, w - 2.0 * pad_x)
    avail_h = max(180.0, h - 2.0 * pad_y - lava_reserve)

    gap_x = max(6.0, min(18.0, avail_w * 0.022))
    gap_y = max(6.0, min(16.0, avail_h * 0.022))

    raw_cw = (avail_w - (cols - 1) * gap_x) / float(cols)
    raw_ch = (avail_h - (rows - 1) * gap_y) / float(rows)

    if is_portrait:
        card_w = raw_cw
        card_h = min(raw_ch, card_w * 1.25)
    else:
        card_h = raw_ch
        card_w = min(raw_cw, card_h * 1.42)

    grid_w = cols * card_w + (cols - 1) * gap_x
    grid_h = rows * card_h + (rows - 1) * gap_y
    margin_x = (w - grid_w) / 2.0
    margin_y = max(pad_y * 0.75, (h - lava_reserve * 0.65 - grid_h) / 2.0)

    sigil_radius = max(13.0, min(card_w, card_h) * 0.29)
    hand_scale = max(0.42, min(1.15, min(w / 780.0, h / 492.0)))

    # Radius obor menyesuaikan ukuran kartu di layar tersebut (1 kartu penuh jernih)
    card_diag = math.hypot(card_w * 0.5, card_h * 0.5)
    light_core_r = max(44.0, card_diag * 0.92)
    light_outer_r = max(light_core_r + 28.0, card_diag * 1.48)

    return {
        "w": w,
        "h": h,
        "is_portrait": is_portrait,
        "cols": cols,
        "rows": rows,
        "card_w": card_w,
        "card_h": card_h,
        "gap_x": gap_x,
        "gap_y": gap_y,
        "margin_x": margin_x,
        "margin_y": margin_y,
        "sigil_radius": sigil_radius,
        "hand_scale": hand_scale,
        "light_core_r": light_core_r,
        "light_outer_r": light_outer_r,
    }


def build_hellscape_background(w: int, h: int) -> tk.PhotoImage:
    w = max(64, int(w))
    h = max(64, int(h))
    img = tk.PhotoImage(width=w, height=h)

    top_rgb = (10, 4, 14)
    bot_rgb = (72, 13, 24)
    lava_start = int(h * 0.91)

    for y in range(h):
        if y < lava_start:
            t = y / float(max(1, lava_start))
            r = int(top_rgb[0] + (bot_rgb[0] - top_rgb[0]) * (t ** 1.35))
            g = int(top_rgb[1] + (bot_rgb[1] - top_rgb[1]) * (t ** 1.35))
            b = int(top_rgb[2] + (bot_rgb[2] - top_rgb[2]) * (t ** 1.35))
        else:
            lt = (y - lava_start) / float(max(1, h - lava_start))
            r = int(185 - 55 * lt)
            g = int(58 - 36 * lt)
            b = int(14 + 8 * lt)
        hex_col = f"#{r:02x}{g:02x}{b:02x}"
        img.put(hex_col, to=(0, y, w, y + 1))

    return img


def draw_hellscape_details(canvas: tk.Canvas, w: int, h: int, fire_tick: float):
    sx = w / 780.0
    sy = h / 492.0

    stalactites = [
        (0, 0, 55 * sx, 0, 26 * sx, 64 * sy),
        (45 * sx, 0, 105 * sx, 0, 74 * sx, 44 * sy),
        (675 * sx, 0, 735 * sx, 0, 706 * sx, 48 * sy),
        (725 * sx, 0, w, 0, 756 * sx, 68 * sy),
    ]
    for pts in stalactites:
        canvas.create_polygon(*pts, fill="#120814", outline="#450A0A", width=1)

    pw = max(14.0, 34.0 * sx)
    lava_y = h - max(22.0, 36.0 * sy)
    left_pillar = [0, 0, pw, 0, pw * 0.78, h * 0.34, pw * 0.92, h * 0.68, pw * 1.15, lava_y, 0, lava_y]
    right_pillar = [w, 0, w - pw, 0, w - pw * 0.78, h * 0.34, w - pw * 0.92, h * 0.68, w - pw * 1.15, lava_y, w, lava_y]
    canvas.create_polygon(left_pillar, fill="#140916", outline="#3B0D18", width=1.5)
    canvas.create_polygon(right_pillar, fill="#140916", outline="#3B0D18", width=1.5)

    cx, cy = w / 2.0, h / 2.0 - 4.0 * sy
    r_altar = min(w, h) * 0.38
    canvas.create_oval(cx - r_altar, cy - r_altar, cx + r_altar, cy + r_altar, outline="#2D0A16", width=2)
    p_verts = []
    for k in range(5):
        ang = math.radians(90 + k * 144)
        p_verts.extend([cx + r_altar * 0.96 * math.cos(ang), cy + r_altar * 0.96 * math.sin(ang)])
    canvas.create_polygon(p_verts, outline="#290914", fill="", width=2)

    layers = [
        ("#991B1B", 40.0 * sy, 15.0 * sy, 2.2, 0.0),
        ("#EA580C", 27.0 * sy, 11.0 * sy, 3.1, 1.4),
        ("#FACC15", 15.0 * sy, 6.5 * sy, 4.3, 2.7),
    ]
    base_y = h - max(12.0, 20.0 * sy)
    for col, base_h, amp, freq, phase_off in layers:
        pts = [0, h, 0, base_y - base_h]
        steps = 30
        for i in range(steps + 1):
            x = (w / float(steps)) * i
            edge_factor = 1.55 if (x < w * 0.10 or x > w * 0.90) else 1.0
            wave = (
                math.sin(x * 0.025 * freq + fire_tick * 4.5 + phase_off) * amp
                + math.cos(x * 0.055 * freq - fire_tick * 6.0) * (amp * 0.5)
            )
            fy = base_y - (base_h + wave) * edge_factor
            pts.extend([x, fy])
        pts.extend([w, base_y - base_h, w, h])
        canvas.create_polygon(pts, fill=col, outline="", smooth=True)


# ==============================================================================
# RENDERER VEKTOR SKALABEL: 36 SIMBOL SATANIC & GOETIC (TANPA LABEL TEKS)
# ==============================================================================
def draw_satanic_sigil(canvas: tk.Canvas, sigil_id: str, cx: float, cy: float,
                       radius: float = 29.0, sx: float = 1.0):
    if sx < 0.08:
        return

    glow = "#DC2626"
    fg = "#F8FAFC"
    gold = "#FACC15"

    s = radius / 29.0
    w_glow = max(2.2, 4.5 * s)
    w_fg = max(1.3, 2.2 * s)
    w_gold = max(1.3, 2.5 * s)

    def px(x_off: float) -> float:
        return cx + x_off * s * sx

    def py(y_off: float) -> float:
        return cy + y_off * s

    if sigil_id == "baphomet":
        r = radius
        canvas.create_oval(cx - r * sx, cy - r, cx + r * sx, cy + r, outline=glow, width=w_glow)
        canvas.create_oval(cx - r * sx, cy - r, cx + r * sx, cy + r, outline=gold, width=max(1.0, 1.5 * s))
        r_in = r - 4.5 * s
        pts = []
        for k in range(5):
            ang = math.radians(90 + k * 144)
            pts.extend([cx + r_in * sx * math.cos(ang), cy + r_in * math.sin(ang)])
        canvas.create_polygon(pts, outline=glow, fill="", width=w_glow)
        canvas.create_polygon(pts, outline=fg, fill="", width=w_fg)
        canvas.create_arc(px(-14), py(-18), px(-2), py(-4), start=20, extent=160, style=tk.ARC, outline=gold, width=w_gold)
        canvas.create_arc(px(2), py(-18), px(14), py(-4), start=0, extent=160, style=tk.ARC, outline=gold, width=w_gold)
        canvas.create_polygon(px(-7), py(-3), px(7), py(-3), px(0), py(12), outline=gold, fill="", width=w_fg)

    elif sigil_id == "leviathan":
        canvas.create_line(px(0), py(-26), px(0), py(10), fill=glow, width=w_glow)
        canvas.create_line(px(0), py(-26), px(0), py(10), fill=fg, width=w_fg)
        canvas.create_line(px(-13), py(-17), px(13), py(-17), fill=fg, width=w_gold)
        canvas.create_line(px(-17), py(-6), px(17), py(-6), fill=fg, width=w_gold)
        canvas.create_oval(px(-18), py(8), px(0), py(23), outline=gold, width=w_gold)
        canvas.create_oval(px(0), py(8), px(18), py(23), outline=gold, width=w_gold)

    elif sigil_id == "lucifer":
        canvas.create_line(px(-20), py(-22), px(0), py(8), fill=glow, width=w_glow)
        canvas.create_line(px(20), py(-22), px(0), py(8), fill=glow, width=w_glow)
        canvas.create_line(px(-20), py(-22), px(0), py(8), fill=fg, width=w_fg)
        canvas.create_line(px(20), py(-22), px(0), py(8), fill=fg, width=w_fg)
        canvas.create_line(px(-16), py(-11), px(16), py(-11), fill=gold, width=w_gold)
        canvas.create_polygon(px(-11), py(-11), px(11), py(-11), px(0), py(22), outline=fg, fill="", width=w_fg)
        canvas.create_line(px(-12), py(24), px(7), py(6), fill=gold, width=w_gold)
        canvas.create_line(px(12), py(24), px(-7), py(6), fill=gold, width=w_gold)

    elif sigil_id == "petrine_cross":
        canvas.create_line(px(0), py(-26), px(0), py(26), fill=glow, width=max(3.5, 7.0 * s))
        canvas.create_line(px(-18), py(11), px(18), py(11), fill=glow, width=max(3.5, 7.0 * s))
        canvas.create_line(px(0), py(-24), px(0), py(24), fill=fg, width=w_gold)
        canvas.create_line(px(-16), py(11), px(16), py(11), fill=fg, width=w_gold)

    elif sigil_id == "beast_666":
        r = radius - 1.0 * s
        canvas.create_oval(cx - r * sx, cy - r, cx + r * sx, cy + r, outline=glow, width=w_glow)
        canvas.create_oval(cx - (r - 3 * s) * sx, cy - (r - 3 * s), cx + (r - 3 * s) * sx, cy + (r - 3 * s),
                           outline=gold, width=max(1.0, 1.5 * s))
        if sx > 0.42:
            fsize = max(9, int(round(16 * s)))
            canvas.create_text(cx, cy, text="666", fill=fg, font=("Georgia", fsize, "bold"))

    elif sigil_id == "sigil_of_lilith":
        canvas.create_arc(px(-20), py(-25), px(16), py(12), start=55, extent=250, style=tk.ARC, outline=glow, width=w_glow)
        canvas.create_arc(px(-20), py(-25), px(16), py(12), start=55, extent=250, style=tk.ARC, outline=fg, width=w_gold)
        canvas.create_line(px(-2), py(8), px(-2), py(26), fill=gold, width=w_gold)
        canvas.create_line(px(-12), py(18), px(8), py(18), fill=gold, width=w_gold)

    elif sigil_id == "goat_hexagram":
        r = radius - 1.0 * s
        pts = [(cx + r * sx * math.cos(math.radians(-90 + k * 60)), cy + r * math.sin(math.radians(-90 + k * 60))) for k in range(6)]
        order = [0, 2, 4, 1, 3, 5]
        for i in range(6):
            p1, p2 = pts[order[i]], pts[order[(i + 1) % 6]]
            canvas.create_line(p1[0], p1[1], p2[0], p2[1], fill=glow, width=w_glow)
            canvas.create_line(p1[0], p1[1], p2[0], p2[1], fill=fg, width=w_fg)
        canvas.create_oval(px(-7), py(-7), px(7), py(7), outline=gold, fill=BG_CARD_FACE, width=w_gold)

    elif sigil_id == "sigil_astaroth":
        canvas.create_polygon(px(0), py(-25), px(-21), py(17), px(21), py(17), outline=glow, fill="", width=w_glow)
        canvas.create_polygon(px(0), py(-25), px(-21), py(17), px(21), py(17), outline=fg, fill="", width=w_fg)
        canvas.create_line(px(-20), py(-6), px(20), py(-6), fill=gold, width=w_gold)
        canvas.create_line(px(0), py(-25), px(0), py(25), fill=gold, width=w_gold)
        canvas.create_oval(px(-5), py(18), px(5), py(26), outline=fg, width=w_fg)

    elif sigil_id == "brimstone_sulfur":
        canvas.create_polygon(px(0), py(-5), px(-21), py(24), px(21), py(24), outline=glow, fill="", width=w_glow)
        canvas.create_polygon(px(0), py(-5), px(-21), py(24), px(21), py(24), outline=fg, fill="", width=w_fg)
        canvas.create_line(px(0), py(-26), px(0), py(-5), fill=gold, width=w_gold)
        canvas.create_line(px(-13), py(-17), px(13), py(-17), fill=gold, width=w_gold)

    elif sigil_id == "sigil_asmodeus":
        canvas.create_line(px(-19), py(-19), px(19), py(-19), fill=fg, width=w_gold)
        canvas.create_line(px(0), py(-25), px(0), py(24), fill=fg, width=w_gold)
        canvas.create_oval(px(-15), py(-11), px(15), py(13), outline=glow, width=w_glow)
        canvas.create_oval(px(-15), py(-11), px(15), py(13), outline=gold, width=w_gold)
        canvas.create_line(px(-16), py(21), px(16), py(21), fill=fg, width=w_gold)

    elif sigil_id == "sigil_beelzebub":
        canvas.create_arc(px(-22), py(-14), px(22), py(18), start=190, extent=160, style=tk.ARC, outline=glow, width=w_glow)
        canvas.create_arc(px(-22), py(-14), px(22), py(18), start=190, extent=160, style=tk.ARC, outline=gold, width=w_gold)
        for ox, top_y in [(-14, -18), (0, -26), (14, -18)]:
            canvas.create_line(px(ox), py(14), px(ox), py(top_y), fill=glow, width=w_glow)
            canvas.create_line(px(ox), py(14), px(ox), py(top_y), fill=fg, width=w_fg)
        canvas.create_line(px(-10), py(23), px(10), py(23), fill=gold, width=w_gold)
        canvas.create_line(px(0), py(14), px(0), py(26), fill=fg, width=w_fg)

    elif sigil_id == "sigil_belial":
        canvas.create_line(px(-21), py(-22), px(21), py(22), fill=glow, width=w_glow)
        canvas.create_line(px(21), py(-22), px(-21), py(22), fill=glow, width=w_glow)
        canvas.create_line(px(-21), py(-22), px(21), py(22), fill=fg, width=w_fg)
        canvas.create_line(px(21), py(-22), px(-21), py(22), fill=fg, width=w_fg)
        canvas.create_polygon(px(0), py(-14), px(14), py(0), px(0), py(14), px(-14), py(0),
                              outline=gold, fill=BG_CARD_FACE, width=w_gold)
        canvas.create_oval(px(-4), py(-4), px(4), py(4), fill=gold, outline="")

    elif sigil_id == "sigil_azazel":
        canvas.create_line(px(0), py(-26), px(0), py(25), fill=glow, width=w_glow)
        canvas.create_line(px(0), py(-26), px(0), py(25), fill=fg, width=w_fg)
        canvas.create_line(px(-15), py(-15), px(15), py(-15), fill=gold, width=w_gold)
        canvas.create_arc(px(-16), py(-8), px(16), py(22), start=210, extent=230, style=tk.ARC, outline=glow, width=w_glow)
        canvas.create_arc(px(-16), py(-8), px(16), py(22), start=210, extent=230, style=tk.ARC, outline=gold, width=w_gold)

    elif sigil_id == "sigil_paimon":
        canvas.create_polygon(px(-16), py(-12), px(-16), py(-24), px(-8), py(-17), px(0), py(-26),
                              px(8), py(-17), px(16), py(-24), px(16), py(-12), outline=gold, fill="", width=w_gold)
        canvas.create_oval(px(-12), py(-11), px(12), py(11), outline=glow, width=w_glow)
        canvas.create_oval(px(-12), py(-11), px(12), py(11), outline=fg, width=w_fg)
        canvas.create_line(px(0), py(11), px(0), py(25), fill=fg, width=w_fg)
        canvas.create_line(px(0), py(18), px(-14), py(26), fill=gold, width=w_gold)
        canvas.create_line(px(0), py(18), px(14), py(26), fill=gold, width=w_gold)

    elif sigil_id == "sigil_baal":
        for x1, y1, x2, y2 in [(-18, -14, 18, 14), (18, -14, -18, 14)]:
            canvas.create_line(px(x1), py(y1), px(x2), py(y2), fill=glow, width=w_glow)
            canvas.create_line(px(x1), py(y1), px(x2), py(y2), fill=fg, width=w_fg)
        for ox, oy in [(-18, -14), (18, -14), (-18, 14), (18, 14)]:
            canvas.create_oval(px(ox - 4), py(oy - 4), px(ox + 4), py(oy + 4), outline=gold, fill=BG_CARD_FACE, width=w_fg)
        canvas.create_arc(px(-13), py(-27), px(13), py(-9), start=190, extent=160, style=tk.ARC, outline=gold, width=w_gold)
        canvas.create_line(px(0), py(-12), px(0), py(24), fill=gold, width=w_gold)

    elif sigil_id == "sigil_stolas":
        canvas.create_line(px(-20), py(-10), px(-10), py(-24), px(0), py(-14), px(10), py(-24), px(20), py(-10),
                           fill=gold, width=w_gold)
        canvas.create_polygon(px(0), py(-10), px(20), py(6), px(0), py(24), px(-20), py(6),
                              outline=glow, fill="", width=w_glow)
        canvas.create_polygon(px(0), py(-10), px(20), py(6), px(0), py(24), px(-20), py(6),
                              outline=fg, fill="", width=w_fg)
        canvas.create_oval(px(-11), py(1), px(-2), py(10), outline=gold, width=w_fg)
        canvas.create_oval(px(2), py(1), px(11), py(10), outline=gold, width=w_fg)

    elif sigil_id == "sigil_foras":
        canvas.create_polygon(px(-18), py(-21), px(18), py(-21), px(-18), py(21), px(18), py(21),
                              outline=glow, fill="", width=w_glow)
        canvas.create_polygon(px(-18), py(-21), px(18), py(-21), px(-18), py(21), px(18), py(21),
                              outline=fg, fill="", width=w_fg)
        canvas.create_line(px(-22), py(0), px(22), py(0), fill=gold, width=w_gold)
        canvas.create_oval(px(-5), py(-5), px(5), py(5), fill=gold, outline="")

    elif sigil_id == "sigil_valac":
        canvas.create_line(px(0), py(-26), px(0), py(25), fill=fg, width=w_gold)
        canvas.create_line(px(-11), py(-15), px(11), py(-15), fill=gold, width=w_gold)
        serpent = [
            px(-15), py(-10),
            px(16), py(-4),
            px(-16), py(7),
            px(15), py(16),
            px(-6), py(24),
        ]
        canvas.create_line(serpent, fill=glow, width=w_glow, smooth=True)
        canvas.create_line(serpent, fill=gold, width=w_fg, smooth=True)

    elif sigil_id == "sigil_bune":
        r = radius - 1.0 * s
        canvas.create_oval(cx - r * sx, cy - r, cx + r * sx, cy + r, outline=glow, width=w_glow)
        canvas.create_oval(cx - r * sx, cy - r, cx + r * sx, cy + r, outline=gold, width=max(1.0, 1.5 * s))
        for k in range(3):
            a1 = math.radians(-90 + k * 120)
            a2 = math.radians(-90 + k * 120 + 145)
            a3 = math.radians(-90 + k * 120 - 145)
            p1 = (px(22 * math.cos(a1)), py(22 * math.sin(a1)))
            p2 = (px(13 * math.cos(a2)), py(13 * math.sin(a2)))
            p3 = (px(13 * math.cos(a3)), py(13 * math.sin(a3)))
            canvas.create_polygon(p1[0], p1[1], p2[0], p2[1], p3[0], p3[1], outline=fg, fill="", width=w_fg)

    elif sigil_id == "sigil_marbas":
        canvas.create_line(px(0), py(-22), px(0), py(22), fill=fg, width=w_gold)
        canvas.create_oval(px(-5), py(-26), px(5), py(-18), outline=gold, width=w_fg)
        canvas.create_oval(px(-5), py(18), px(5), py(26), outline=gold, width=w_fg)
        bolt = [px(-18), py(-12), px(14), py(-4), px(-14), py(5), px(18), py(13)]
        canvas.create_line(bolt, fill=glow, width=w_glow)
        canvas.create_line(bolt, fill=gold, width=w_gold)

    elif sigil_id == "sigil_abaddon":
        canvas.create_oval(px(-11), py(-26), px(11), py(-8), outline=glow, width=w_glow)
        canvas.create_oval(px(-11), py(-26), px(11), py(-8), outline=gold, width=w_gold)
        canvas.create_line(px(0), py(-8), px(0), py(25), fill=fg, width=w_gold)
        canvas.create_line(px(-9), py(-2), px(9), py(-2), fill=gold, width=w_gold)
        canvas.create_line(px(0), py(11), px(13), py(11), fill=fg, width=w_gold)
        canvas.create_line(px(0), py(18), px(10), py(18), fill=gold, width=w_gold)
        canvas.create_line(px(0), py(24), px(14), py(24), fill=fg, width=w_gold)

    elif sigil_id == "eye_of_providence_dark":
        canvas.create_polygon(px(-24), py(-18), px(24), py(-18), px(0), py(24), outline=glow, fill="", width=w_glow)
        canvas.create_polygon(px(-24), py(-18), px(24), py(-18), px(0), py(24), outline=fg, fill="", width=w_fg)
        canvas.create_oval(px(-12), py(-11), px(12), py(3), outline=gold, fill=BG_CARD_FACE, width=w_fg)
        canvas.create_line(px(0), py(-10), px(0), py(2), fill=ACCENT_RED, width=w_gold)

    elif sigil_id == "ouroboros_serpent":
        r = radius - 3.0 * s
        canvas.create_arc(cx - r * sx, cy - r, cx + r * sx, cy + r, start=25, extent=315, style=tk.ARC, outline=glow, width=max(3.5, 7.0 * s))
        canvas.create_arc(cx - r * sx, cy - r, cx + r * sx, cy + r, start=25, extent=315, style=tk.ARC, outline=gold, width=w_gold)
        canvas.create_polygon(px(14), py(-24), px(25), py(-14), px(11), py(-11), fill=fg, outline=glow, width=1.2)
        canvas.create_oval(px(-10), py(-10), px(10), py(10), outline="#7F1D1D", width=1.2)

    elif sigil_id == "pentagram_upright_flame":
        r = radius - 1.0 * s
        pts = []
        for k in range(5):
            ang = math.radians(-90 + k * 144)
            pts.extend([cx + r * sx * math.cos(ang), cy + r * math.sin(ang)])
        canvas.create_polygon(pts, outline=glow, fill="", width=w_glow)
        canvas.create_polygon(pts, outline=fg, fill="", width=w_fg)
        canvas.create_oval(px(-9), py(-9), px(9), py(9), outline=gold, width=w_fg)

    elif sigil_id == "black_sun_wheel":
        r_out = radius - 1.0 * s
        r_in = 10.0 * s
        canvas.create_oval(cx - r_out * sx, cy - r_out, cx + r_out * sx, cy + r_out, outline=glow, width=w_glow)
        canvas.create_oval(cx - r_out * sx, cy - r_out, cx + r_out * sx, cy + r_out, outline=gold, width=max(1.0, 1.5 * s))
        canvas.create_oval(cx - r_in * sx, cy - r_in, cx + r_in * sx, cy + r_in, outline=fg, width=w_fg)
        for k in range(12):
            a1 = math.radians(k * 30)
            a2 = math.radians(k * 30 + 18)
            x1, y1 = cx + r_in * sx * math.cos(a1), cy + r_in * math.sin(a1)
            xm, ym = px(19 * math.cos(a1)), py(19 * math.sin(a1))
            x2, y2 = cx + (r_out - 2 * s) * sx * math.cos(a2), cy + (r_out - 2 * s) * math.sin(a2)
            canvas.create_line(x1, y1, xm, ym, x2, y2, fill=fg, width=w_fg)

    elif sigil_id == "chaos_star":
        for k in range(8):
            ang = math.radians(k * 45)
            r_end = radius - 1.0 * s if k % 2 == 0 else radius - 5.0 * s
            ex, ey = cx + r_end * sx * math.cos(ang), cy + r_end * math.sin(ang)
            canvas.create_line(cx, cy, ex, ey, fill=glow, width=w_glow)
            canvas.create_line(cx, cy, ex, ey, fill=fg, width=w_fg)
            a_l = ang + math.radians(150)
            a_r = ang - math.radians(150)
            canvas.create_line(ex, ey, ex + 6 * s * sx * math.cos(a_l), ey + 6 * s * math.sin(a_l), fill=gold, width=w_fg)
            canvas.create_line(ex, ey, ex + 6 * s * sx * math.cos(a_r), ey + 6 * s * math.sin(a_r), fill=gold, width=w_fg)
        canvas.create_oval(px(-5), py(-5), px(5), py(5), fill=gold, outline=glow, width=1.2)

    elif sigil_id == "alchemical_antimony":
        canvas.create_line(px(0), py(-26), px(0), py(-7), fill=gold, width=w_gold)
        canvas.create_line(px(-12), py(-18), px(12), py(-18), fill=gold, width=w_gold)
        canvas.create_oval(px(-17), py(-7), px(17), py(25), outline=glow, width=w_glow)
        canvas.create_oval(px(-17), py(-7), px(17), py(25), outline=fg, width=w_fg)
        canvas.create_oval(px(-6), py(4), px(6), py(15), outline=gold, width=w_fg)

    elif sigil_id == "horned_god_trident":
        canvas.create_arc(px(-23), py(-24), px(23), py(14), start=185, extent=170, style=tk.ARC, outline=glow, width=w_glow)
        canvas.create_arc(px(-23), py(-24), px(23), py(14), start=185, extent=170, style=tk.ARC, outline=gold, width=w_gold)
        canvas.create_line(px(0), py(-26), px(0), py(26), fill=glow, width=w_glow)
        canvas.create_line(px(0), py(-26), px(0), py(26), fill=fg, width=w_fg)
        canvas.create_polygon(px(0), py(-27), px(-7), py(-15), px(7), py(-15), fill=gold, outline="")

    elif sigil_id == "sigil_dantalion":
        canvas.create_line(px(0), py(-25), px(0), py(25), fill=glow, width=w_glow)
        canvas.create_line(px(0), py(-25), px(0), py(25), fill=fg, width=w_fg)
        canvas.create_arc(px(-22), py(-22), px(-2), py(2), start=90, extent=180, style=tk.ARC, outline=gold, width=w_gold)
        canvas.create_arc(px(2), py(-22), px(22), py(2), start=270, extent=180, style=tk.ARC, outline=gold, width=w_gold)
        canvas.create_line(px(-16), py(14), px(16), py(14), fill=fg, width=w_gold)
        canvas.create_oval(px(-4), py(10), px(4), py(18), fill=gold, outline="")

    elif sigil_id == "sigil_focalor":
        canvas.create_line(px(-18), py(-14), px(18), py(-14), fill=gold, width=w_gold)
        for ox in (-15, 0, 15):
            canvas.create_line(px(ox), py(-23), px(ox), py(6), fill=glow, width=w_glow)
            canvas.create_line(px(ox), py(-23), px(ox), py(6), fill=fg, width=w_fg)
        canvas.create_arc(px(-17), py(-6), px(17), py(24), start=180, extent=180, style=tk.ARC, outline=gold, width=w_gold)
        canvas.create_line(px(0), py(6), px(0), py(26), fill=fg, width=w_fg)

    elif sigil_id == "sigil_sitri":
        canvas.create_polygon(px(0), py(-25), px(18), py(0), px(0), py(25), px(-18), py(0),
                              outline=glow, fill="", width=w_glow)
        canvas.create_polygon(px(0), py(-25), px(18), py(0), px(0), py(25), px(-18), py(0),
                              outline=fg, fill="", width=w_fg)
        canvas.create_line(px(-22), py(-8), px(22), py(-8), fill=gold, width=w_gold)
        canvas.create_line(px(-22), py(8), px(22), py(8), fill=gold, width=w_gold)
        canvas.create_oval(px(-5), py(-5), px(5), py(5), outline=gold, width=w_fg)

    elif sigil_id == "sigil_andras":
        canvas.create_line(px(-18), py(-24), px(18), py(24), fill=glow, width=w_glow)
        canvas.create_line(px(18), py(-24), px(-18), py(24), fill=glow, width=w_glow)
        canvas.create_line(px(-18), py(-24), px(18), py(24), fill=fg, width=w_fg)
        canvas.create_line(px(18), py(-24), px(-18), py(24), fill=fg, width=w_fg)
        canvas.create_line(px(-21), py(0), px(21), py(0), fill=gold, width=w_gold)
        canvas.create_polygon(px(0), py(-26), px(-6), py(-14), px(6), py(-14), fill=gold, outline="")

    elif sigil_id == "sigil_malphas":
        canvas.create_polygon(px(-14), py(24), px(-10), py(-12), px(10), py(-12), px(14), py(24),
                              outline=glow, fill="", width=w_glow)
        canvas.create_polygon(px(-14), py(24), px(-10), py(-12), px(10), py(-12), px(14), py(24),
                              outline=fg, fill="", width=w_fg)
        canvas.create_line(px(-22), py(-20), px(0), py(-12), px(22), py(-20), fill=gold, width=w_gold)
        canvas.create_line(px(-12), py(6), px(12), py(6), fill=gold, width=w_gold)

    elif sigil_id == "sigil_vapula":
        r = radius - 3.0 * s
        canvas.create_oval(cx - r * sx, cy - r, cx + r * sx, cy + r, outline=glow, width=w_glow)
        canvas.create_oval(cx - r * sx, cy - r, cx + r * sx, cy + r, outline=fg, width=w_fg)
        canvas.create_line(px(-18), py(-10), px(0), py(16), px(18), py(-10), fill=gold, width=w_gold)
        canvas.create_line(px(-18), py(10), px(0), py(-16), px(18), py(10), fill=gold, width=w_gold)

    elif sigil_id == "sigil_seere":
        canvas.create_line(px(-20), py(-22), px(14), py(-22), px(-14), py(2), px(20), py(2),
                           fill=glow, width=w_glow)
        canvas.create_line(px(-20), py(-22), px(14), py(-22), px(-14), py(2), px(20), py(2),
                           fill=fg, width=w_fg)
        canvas.create_line(px(0), py(-26), px(0), py(26), fill=gold, width=w_gold)
        canvas.create_oval(px(-7), py(12), px(7), py(25), outline=fg, width=w_fg)

    elif sigil_id == "sigil_gremory":
        canvas.create_arc(px(-18), py(-25), px(18), py(3), start=190, extent=160, style=tk.ARC, outline=glow, width=w_glow)
        canvas.create_arc(px(-18), py(-25), px(18), py(3), start=190, extent=160, style=tk.ARC, outline=gold, width=w_gold)
        canvas.create_line(px(0), py(-8), px(0), py(24), fill=fg, width=w_gold)
        canvas.create_polygon(px(-13), py(12), px(13), py(12), px(0), py(25), outline=gold, fill="", width=w_fg)


# ==============================================================================
# RENDERER TANGAN SETAN MULTI-SENDI (SKALABEL UNTUK HP & PC)
# ==============================================================================
def draw_demon_hand(canvas: tk.Canvas, side: str, x: float, y: float,
                    scale: float = 1.0, wrist_angle: float = 0.0,
                    finger_phases: tuple = (0.0, 0.0, 0.0, 0.0), thumb_flex: float = 0.0):
    d = 1.0 if side == "left" else -1.0
    ang = math.radians(wrist_angle) * d
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(lx: float, ly: float):
        lx_s = lx * scale
        ly_s = ly * scale
        rx = lx_s * d * ca - ly_s * sa
        ry = lx_s * d * sa + ly_s * ca
        return x + rx, y + ry

    skin_dark = "#3B070A"
    skin_mid = "#7F1D1D"
    skin_hi = "#DC2626"
    lava_glow = "#F97316"
    lava_core = "#FACC15"
    claw_dark = "#090D16"
    claw_edge = "#F8FAFC"

    arm_pts = [*rot(-360, -44), *rot(-46, -30), *rot(-42, 32), *rot(-360, 50)]
    canvas.create_polygon(arm_pts, fill=skin_dark, outline="#991B1B", width=max(1.2, 2.0 * scale))

    v1 = [*rot(-280, -12), *rot(-160, -4), *rot(-56, -13)]
    v2 = [*rot(-260, 15), *rot(-145, 9), *rot(-52, 17)]
    canvas.create_line(v1, fill=lava_glow, width=max(1.8, 3.5 * scale), smooth=True)
    canvas.create_line(v1, fill=lava_core, width=max(0.8, 1.2 * scale), smooth=True)
    canvas.create_line(v2, fill=lava_glow, width=max(1.8, 3.5 * scale), smooth=True)
    canvas.create_line(v2, fill=lava_core, width=max(0.8, 1.2 * scale), smooth=True)

    cuff_pts = [*rot(-58, -35), *rot(-38, -33), *rot(-36, 35), *rot(-56, 37)]
    canvas.create_polygon(cuff_pts, fill="#1E293B", outline="#94A3B8", width=max(1.2, 2.0 * scale))
    spike_top = [*rot(-53, -35), *rot(-47, -51), *rot(-40, -34)]
    spike_bot = [*rot(-51, 36), *rot(-45, 52), *rot(-38, 35)]
    canvas.create_polygon(spike_top, fill="#CBD5E1", outline="#475569", width=1)
    canvas.create_polygon(spike_bot, fill="#CBD5E1", outline="#475569", width=1)

    palm_pts = [
        *rot(-38, -32), *rot(-6, -36), *rot(15, -19),
        *rot(17, 19), *rot(-8, 34), *rot(-38, 32),
    ]
    canvas.create_polygon(palm_pts, fill=skin_mid, outline=skin_hi, width=max(1.2, 2.0 * scale), smooth=True)

    rc = rot(-14, 0)
    r_orb = max(4.0, 8.0 * scale)
    r_in = max(1.8, 3.0 * scale)
    canvas.create_oval(rc[0] - r_orb, rc[1] - r_orb, rc[0] + r_orb, rc[1] + r_orb, outline=lava_glow, width=max(1.2, 2.0 * scale))
    canvas.create_oval(rc[0] - r_in, rc[1] - r_in, rc[0] + r_in, rc[1] + r_in, fill=lava_core, outline="")

    finger_y = [-25.0, -9.5, 6.5, 21.0]
    finger_len = [38.0, 46.0, 43.0, 34.0]

    for idx, (fy, flen) in enumerate(zip(finger_y, finger_len)):
        flex = finger_phases[idx]
        knuckle = rot(9, fy)
        mid_lx = 9 + flen * (0.58 - flex * 0.14)
        mid_ly = fy - 6.0 + flex * 5.0
        tip_lx = 9 + flen * (1.0 - flex * 0.28)
        tip_ly = fy + 2.0 + flex * 13.0

        mid_pt = rot(mid_lx, mid_ly)
        tip_pt = rot(tip_lx, tip_ly)

        canvas.create_line(knuckle[0], knuckle[1], mid_pt[0], mid_pt[1], tip_pt[0], tip_pt[1],
                           fill=skin_hi, width=max(4.5, 9.5 * scale), capstyle=tk.ROUND, smooth=True)
        canvas.create_line(knuckle[0], knuckle[1], mid_pt[0], mid_pt[1], tip_pt[0], tip_pt[1],
                           fill=skin_dark, width=max(2.0, 4.0 * scale), capstyle=tk.ROUND, smooth=True)

        claw_tip = rot(tip_lx + (19.0 - flex * 4.5), tip_ly + (6.5 + flex * 7.5))
        claw_up = rot(tip_lx - 2, tip_ly - 3.8)
        claw_dn = rot(tip_lx - 2, tip_ly + 3.8)
        canvas.create_polygon(claw_up[0], claw_up[1], claw_tip[0], claw_tip[1], claw_dn[0], claw_dn[1],
                              fill=claw_dark, outline=claw_edge, width=1)

    th_base = rot(-10, 27)
    th_mid = rot(4, 36 - thumb_flex * 5)
    th_tip = rot(18 - thumb_flex * 5, 43 - thumb_flex * 10)
    th_claw = rot(33 - thumb_flex * 6, 40 - thumb_flex * 12)
    canvas.create_line(th_base[0], th_base[1], th_mid[0], th_mid[1], th_tip[0], th_tip[1],
                       fill=skin_hi, width=max(4.8, 10.0 * scale), capstyle=tk.ROUND, smooth=True)
    c_u = rot(16 - thumb_flex * 5, 40 - thumb_flex * 10)
    c_d = rot(17 - thumb_flex * 5, 46 - thumb_flex * 10)
    canvas.create_polygon(c_u[0], c_u[1], th_claw[0], th_claw[1], c_d[0], c_d[1],
                          fill=claw_dark, outline=claw_edge, width=1)


# ==============================================================================
# OVERLAY KEGELAPAN NIGHTMARE DINAMIS (TOUCH-DRAG HP & MOUSE PC)
# ==============================================================================
def _build_hole_polygon(w: int, h: int, lx: float, ly: float, radius: float, steps: int = 44):
    pad = 240.0
    x_min, y_min = -pad, -pad
    x_max, y_max = w + pad, h + pad

    pts = [
        x_min, y_min,
        x_max, y_min,
        x_max, y_max,
        x_min, y_max,
        x_min, y_min,
        lx, y_min,
    ]
    for i in range(steps + 1):
        theta = (2.0 * math.pi * i) / float(steps)
        px = lx - radius * math.sin(theta)
        py = ly - radius * math.cos(theta)
        pts.extend([px, py])
    pts.extend([lx, y_min])
    return pts


def _build_ring_polygon(lx: float, ly: float, r_in: float, r_out: float, steps: int = 36):
    pts = []
    for i in range(steps + 1):
        theta = (2.0 * math.pi * i) / float(steps)
        pts.extend([lx + r_out * math.sin(theta), ly - r_out * math.cos(theta)])
    for i in range(steps + 1):
        theta = (2.0 * math.pi * i) / float(steps)
        pts.extend([lx - r_in * math.sin(theta), ly - r_in * math.cos(theta)])
    return pts


def draw_nightmare_darkness(canvas: tk.Canvas, w: int, h: int,
                            pointer_x: float, pointer_y: float,
                            focus_x: float, focus_y: float,
                            core_r: float, outer_r: float,
                            pointer_active: bool, pulse_tick: float):
    if not pointer_active:
        core_r *= 0.72
        outer_r *= 0.78

    flicker = math.sin(pulse_tick * 9.5) * 2.0 + math.cos(pulse_tick * 15.0) * 1.1
    r_core = max(32.0, core_r + flicker)
    r_outer = max(r_core + 20.0, outer_r + flicker)

    dark_poly = _build_hole_polygon(w, h, focus_x, focus_y, r_outer, steps=44)
    canvas.create_polygon(dark_poly, fill=PITCH_BLACK, outline="")

    span = r_outer - r_core
    r_m1 = r_core + span * 0.34
    r_m2 = r_core + span * 0.68

    ring_inner = _build_ring_polygon(focus_x, focus_y, r_core, r_m1, steps=36)
    ring_mid = _build_ring_polygon(focus_x, focus_y, r_m1, r_m2, steps=36)
    ring_outer = _build_ring_polygon(focus_x, focus_y, r_m2, r_outer, steps=36)

    canvas.create_polygon(ring_inner, fill=PITCH_BLACK, stipple="gray25", outline="")
    canvas.create_polygon(ring_mid, fill=PITCH_BLACK, stipple="gray50", outline="")
    canvas.create_polygon(ring_outer, fill=PITCH_BLACK, stipple="gray75", outline="")

    canvas.create_oval(
        focus_x - r_core, focus_y - r_core,
        focus_x + r_core, focus_y + r_core,
        outline="#7F1D1D", width=1.5
    )

    if pointer_active:
        canvas.create_oval(
            pointer_x - 15, pointer_y - 15, pointer_x + 15, pointer_y + 15,
            outline="#F97316", width=1
        )
        canvas.create_oval(
            pointer_x - 3.5, pointer_y - 3.5, pointer_x + 3.5, pointer_y + 3.5,
            fill="#FEF08A", outline="#EA580C", width=1
        )


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_sine(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return -(math.cos(math.pi * t) - 1.0) / 2.0


# ==============================================================================
# KOMPONEN FRAME UNIVERSAL — MODE NIGHTMARE (HP TOUCH & DESKTOP MOUSE)
# ==============================================================================
class MemorySatanicNightmareFrame(tk.Frame):
    def __init__(self, master, on_back=None, on_game_over=None):
        super().__init__(master, bg=BG_ABYSS)
        self.on_back = on_back
        self.on_game_over = on_game_over

        self.round_count = 0
        self.active_sigils = []

        self.deck = []
        self.cards = []
        self.embers = []
        self.flipped = []
        self.moves = 0
        self.matches = 0
        self.combo = 0
        self.score = 0

        self.layout = compute_responsive_layout(780, 492)
        self.bg_photo = None
        self._bg_size = (0, 0)
        self._resize_job = None
        self._compact_hud = None

        # State pointer universal (mendukung hover mouse PC & tap/drag jari HP)
        self.pointer_x = 390.0
        self.pointer_y = 246.0
        self.light_x = 390.0
        self.light_y = 246.0
        self.pointer_active = True
        self.hovered_idx = None

        # Deteksi Tap vs Drag untuk layar sentuh HP
        self._touch_down_pos = None
        self._is_dragging_torch = False

        self.phase = "EMERGE"
        self.phase_start = 0.0
        self.busy = True
        self.end_time = 0.0
        self.running = False
        self.loop_id = None
        self.overlay_frame = None

        self._build_ui()
        self.start_round()

    def _slot_center(self, idx: int, lay: dict = None):
        lay = lay or self.layout
        r, c = divmod(idx, lay["cols"])
        cx = lay["margin_x"] + c * (lay["card_w"] + lay["gap_x"]) + lay["card_w"] / 2.0
        cy = lay["margin_y"] + r * (lay["card_h"] + lay["gap_y"]) + lay["card_h"] / 2.0
        return cx, cy

    def _build_ui(self):
        self.topbar = tk.Frame(
            self, bg=BG_PANEL, padx=10, pady=7,
            highlightbackground=BORDER_DARK, highlightthickness=1
        )
        self.topbar.pack(fill=tk.X)

        self.top_row1 = tk.Frame(self.topbar, bg=BG_PANEL)
        self.top_row1.pack(fill=tk.X)

        if self.on_back:
            tk.Button(
                self.top_row1, text="← KEMBALI", font=("Segoe UI", 9, "bold"),
                fg=TEXT_PRIMARY, bg="#2A0E1B", relief=tk.FLAT, cursor="hand2",
                padx=10, pady=3, command=self._handle_back
            ).pack(side=tk.LEFT, padx=(0, 8))

        self.title_label = tk.Label(
            self.top_row1,
            text="🌑 NIGHTMARE ABYSS (1.5x)",
            font=("Segoe UI", 11, "bold"),
            fg=ACCENT_PURPLE,
            bg=BG_PANEL
        )
        self.title_label.pack(side=tk.LEFT)

        self.timer_label = tk.Label(
            self.top_row1, text=f"🔥 {GAME_DURATION:.1f}s", font=("Segoe UI", 13, "bold"),
            fg=ACCENT_GOLD, bg=BG_PANEL
        )
        self.timer_label.pack(side=tk.RIGHT)

        self.status_label = tk.Label(
            self.top_row1, text="Cocok: 0/10 | Langkah: 0 | Skor: 0",
            font=("Segoe UI", 10, "bold"), fg=TEXT_PRIMARY, bg=BG_PANEL
        )
        self.status_label.pack(side=tk.RIGHT, padx=10)

        self.time_bar = tk.Canvas(self, height=6, bg=BG_PANEL, highlightthickness=0)
        self.time_bar.pack(fill=tk.X)

        self.body = tk.Frame(self, bg=BG_ABYSS, padx=8, pady=6)
        self.body.pack(fill=tk.BOTH, expand=True)

        self.board_canvas = tk.Canvas(
            self.body, bg=PITCH_BLACK,
            highlightthickness=2, highlightbackground="#581C87",
            cursor="tcross"
        )
        self.board_canvas.pack(fill=tk.BOTH, expand=True, pady=(0, 6))

        # Bindings Universal: Mouse PC + Touchscreen HP (Tap & Slide Torch)
        self.board_canvas.bind("<Motion>", self._on_pointer_hover)
        self.board_canvas.bind("<Enter>", self._on_pointer_enter)
        self.board_canvas.bind("<Leave>", self._on_pointer_leave)
        self.board_canvas.bind("<ButtonPress-1>", self._on_touch_press)
        self.board_canvas.bind("<B1-Motion>", self._on_touch_drag)
        self.board_canvas.bind("<ButtonRelease-1>", self._on_touch_release)
        self.board_canvas.bind("<Configure>", self._on_canvas_configure)

        self.info_box = tk.Frame(
            self.body, bg=BG_PANEL, padx=12, pady=7,
            highlightbackground=ACCENT_PURPLE, highlightthickness=1
        )
        self.info_box.pack(fill=tk.X)

        self.info_title = tk.Label(
            self.info_box, text="🌑 MODE NIGHTMARE — KEGELAPAN MENYELIMUTI ALTAR...",
            font=("Segoe UI", 9, "bold"), fg=ACCENT_GOLD, bg=BG_PANEL, anchor="w"
        )
        self.info_title.pack(fill=tk.X)

        self.info_desc = tk.Label(
            self.info_box,
            text="Di HP: Geser jari untuk menyapu obor di kegelapan, lalu Tap kartu untuk membuka!",
            font=("Segoe UI", 8), fg=TEXT_SECONDARY, bg=BG_PANEL, justify=tk.LEFT, anchor="w"
        )
        self.info_desc.pack(fill=tk.X)

    def _on_canvas_configure(self, event):
        w, h = max(240, event.width), max(260, event.height)
        if self._resize_job:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(55, lambda: self._apply_viewport_size(w, h))

    def _apply_viewport_size(self, w: int, h: int):
        self._resize_job = None
        new_lay = compute_responsive_layout(w, h)
        self.layout = new_lay

        compact = (w < 560)
        if compact != self._compact_hud:
            self._compact_hud = compact
            self.status_label.pack_forget()
            if compact:
                self.title_label.config(text="🌑 NIGHTMARE", font=("Segoe UI", 10, "bold"))
                self.timer_label.config(font=("Segoe UI", 12, "bold"))
                self.status_label.config(font=("Segoe UI", 9, "bold"))
                self.status_label.pack(in_=self.topbar, side=tk.TOP, anchor="w", pady=(3, 0))
            else:
                self.title_label.config(text="🌑 NIGHTMARE ABYSS (1.5x)", font=("Segoe UI", 12, "bold"))
                self.timer_label.config(font=("Segoe UI", 14, "bold"))
                self.status_label.config(font=("Segoe UI", 10, "bold"))
                self.status_label.pack(in_=self.top_row1, side=tk.RIGHT, padx=12)

        self.info_desc.config(wraplength=max(220, w - 28))

        if self._bg_size != (w, h):
            self._bg_size = (w, h)
            self.bg_photo = build_hellscape_background(w, h)

        self.pointer_x = min(float(w), max(0.0, self.pointer_x))
        self.pointer_y = min(float(h), max(0.0, self.pointer_y))

        for c in self.cards:
            tx, ty = self._slot_center(c["idx"], new_lay)
            c["target_x"] = tx
            c["target_y"] = ty
            if self.phase in ("PEEK_FLIP_OPEN", "PEEK", "PEEK_FLIP_CLOSE", "PLAY", "OVER"):
                c["x"] = tx
                c["y"] = ty

        self._update_hovered_card()

    def _update_pointer(self, x: float, y: float):
        w, h = self.layout["w"], self.layout["h"]
        self.pointer_x = max(0.0, min(float(w), float(x)))
        self.pointer_y = max(0.0, min(float(h), float(y)))
        self.pointer_active = True
        self._update_hovered_card()

    def _on_pointer_hover(self, event):
        self._update_pointer(event.x, event.y)

    def _on_pointer_enter(self, event):
        self._update_pointer(event.x, event.y)

    def _on_pointer_leave(self, _event):
        if not self._is_dragging_torch:
            self.pointer_active = False
            self.hovered_idx = None

    def _on_touch_press(self, event):
        self._touch_down_pos = (event.x, event.y)
        self._is_dragging_torch = False
        self._update_pointer(event.x, event.y)

    def _on_touch_drag(self, event):
        self._update_pointer(event.x, event.y)
        if self._touch_down_pos is not None:
            dist = math.hypot(event.x - self._touch_down_pos[0], event.y - self._touch_down_pos[1])
            if dist >= 14.0:
                self._is_dragging_torch = True

    def _on_touch_release(self, event):
        self._update_pointer(event.x, event.y)
        was_drag = self._is_dragging_torch
        self._touch_down_pos = None
        self._is_dragging_torch = False

        if was_drag:
            return
        self._handle_card_select()

    def _update_hovered_card(self):
        lay = self.layout
        hit_hw = lay["card_w"] / 2.0 + 3.0
        hit_hh = lay["card_h"] / 2.0 + 3.0
        self.hovered_idx = None
        for c in self.cards:
            if abs(self.pointer_x - c["x"]) <= hit_hw and abs(self.pointer_y - c["y"]) <= hit_hh:
                self.hovered_idx = c["idx"]
                break

    def start_round(self):
        if self.loop_id:
            self.after_cancel(self.loop_id)
            self.loop_id = None
        if self.overlay_frame and self.overlay_frame.winfo_exists():
            self.overlay_frame.destroy()
            self.overlay_frame = None

        self.update_idletasks()
        cw = self.board_canvas.winfo_width()
        ch = self.board_canvas.winfo_height()
        if cw > 50 and ch > 50:
            self._apply_viewport_size(cw, ch)
        elif self.bg_photo is None:
            self.bg_photo = build_hellscape_background(self.layout["w"], self.layout["h"])

        self.round_count += 1
        # Ambil 10 simbol baru yang dijamin tidak mengulang game sebelumnya (lintas-sesi)
        selected_10 = SigilDeckRotator.draw_10_sigils()
        self.active_sigils = list(selected_10)
        self.deck = selected_10 * 2
        random.shuffle(self.deck)

        lay = self.layout
        cx_mid = lay["w"] / 2.0
        cy_mid = lay["h"] / 2.0 - 8.0 * lay["hand_scale"]
        self.pointer_x = cx_mid
        self.pointer_y = cy_mid
        self.light_x = cx_mid
        self.light_y = cy_mid

        self.cards = []
        for idx in range(TOTAL_CARDS):
            tx, ty = self._slot_center(idx, lay)
            self.cards.append({
                "idx": idx,
                "x": cx_mid,
                "y": cy_mid - idx * 0.45 * lay["hand_scale"],
                "target_x": tx,
                "target_y": ty,
                "face_up": False,
                "flip_scale": 1.0,
                "matched": False,
                "deal_delay": idx * 0.042,
            })

        self.embers = []
        self.flipped = []
        self.moves = 0
        self.matches = 0
        self.combo = 0
        self.score = 0
        self.busy = True
        self.running = True
        self._update_hovered_card()

        self._set_phase("EMERGE")
        self._update_hud()
        self._anim_loop()

    def _set_phase(self, new_phase: str):
        self.phase = new_phase
        self.phase_start = time.time()
        grid_tag = f"{self.layout['cols']}x{self.layout['rows']}"

        if new_phase == "EMERGE":
            self.busy = True
            self.timer_label.config(text="🌑 SUMMON", fg=ACCENT_RED)
            self.info_title.config(
                text=f"🔥 RONDE #{self.round_count} ({grid_tag}) — MEROTASI 10 SEGEL BARU...",
                fg=ACCENT_RED
            )
            self.info_desc.config(
                text=f"Deck acak dari {len(ALL_SATANIC_SIGILS)} simbol grimoire (selalu berganti tiap main)!",
                fg=TEXT_SECONDARY
            )

        elif new_phase == "SHUFFLE":
            self.busy = True
            self.timer_label.config(text="👹 KOCOK!", fg=ACCENT_RED)
            self.info_title.config(text="👹 TANGAN SETAN MENGOCOK 20 KARTU...", fg=ACCENT_RED)

        elif new_phase == "DEAL":
            self.busy = True
            self.timer_label.config(text="🃏 SEBAR!", fg=ACCENT_GOLD)
            self.info_title.config(text=f"🔥 MENYEBAR KARTU KE PAPAN {grid_tag}...", fg=ACCENT_GOLD)

        elif new_phase == "PEEK_FLIP_OPEN":
            self.busy = True
            for c in self.cards:
                c["x"] = c["target_x"]
                c["y"] = c["target_y"]
            self._update_hovered_card()

        elif new_phase == "PEEK":
            self.busy = True
            for c in self.cards:
                c["face_up"] = True
                c["flip_scale"] = 1.0
            self.timer_label.config(text="👁️ INTIP!", fg=ACCENT_GOLD)
            self.info_title.config(
                text=f"🔦 FASE INTIP ({PEEK_DURATION:.1f}s) — GESER JARI / KURSOR UNTUK MENGINTIP!",
                fg=ACCENT_GOLD
            )
            self.info_desc.config(
                text="Sapu obor cahaya ke seluruh kartu untuk menghafal 10 simbol baru!",
                fg=TEXT_PRIMARY
            )

        elif new_phase == "PEEK_FLIP_CLOSE":
            self.busy = True

        elif new_phase == "PLAY":
            for c in self.cards:
                c["face_up"] = False
                c["flip_scale"] = 1.0
            self.busy = False
            self.end_time = time.time() + GAME_DURATION
            self.info_title.config(
                text=f"🌑 GESER OBOR & TAP KARTU! Cocokkan 10 pasang ({GAME_DURATION:.0f}s)!",
                fg=ACCENT_PURPLE
            )

    def _spawn_ember(self, x: float, y: float, burst: bool = False):
        sc = self.layout["hand_scale"]
        vx = (random.uniform(-110, 110) if burst else random.uniform(-45, 45)) * sc
        vy = (random.uniform(-130, -30) if burst else random.uniform(-95, -25)) * sc
        self.embers.append({
            "x": x + random.uniform(-14, 14) * sc,
            "y": y + random.uniform(-12, 12) * sc,
            "vx": vx,
            "vy": vy,
            "life": 1.0,
            "size": random.uniform(2.8, 5.5) * max(0.65, sc),
            "color": random.choice(["#EF4444", "#F97316", "#FACC15", "#FEF9C3"]),
        })

    def _update_embers(self, dt: float):
        alive = []
        for e in self.embers:
            e["x"] += e["vx"] * dt
            e["y"] += e["vy"] * dt
            e["life"] -= dt * 1.9
            if e["life"] > 0:
                alive.append(e)
        self.embers = alive

    def _draw_single_card(self, card: dict):
        cv = self.board_canvas
        lay = self.layout
        cx, cy = card["x"], card["y"]
        sx = max(0.08, card["flip_scale"])
        hw = (lay["card_w"] / 2.0) * sx
        hh = lay["card_h"] / 2.0

        sigil_id = self.deck[card["idx"]]
        is_matched = card["matched"]
        is_up = card["face_up"]
        is_hovered = (self.hovered_idx == card["idx"] and self.phase in ("PEEK", "PLAY"))

        if is_matched:
            bg_col = BG_CARD_MATCHED
            border_col = ACCENT_GREEN
            inner_col = "#065F46"
        elif is_up:
            bg_col = BG_CARD_FACE
            border_col = ACCENT_GOLD
            inner_col = "#991B1B"
        elif is_hovered:
            bg_col = "#281022"
            border_col = ACCENT_ORANGE
            inner_col = "#7C2D12"
        else:
            bg_col = BG_CARD_BACK
            border_col = "#991B1B"
            inner_col = "#450A0A"

        x1, y1 = cx - hw, cy - hh
        x2, y2 = cx + hw, cy + hh
        sh = max(2.0, 3.5 * lay["hand_scale"])

        cv.create_rectangle(x1 + sh, y1 + sh, x2 + sh, y2 + sh, fill="#050206", outline="")
        cv.create_rectangle(x1, y1, x2, y2, fill=bg_col, outline=border_col, width=max(1.6, 2.3 * lay["hand_scale"]))

        if sx > 0.25:
            ins_x = max(2.5, 5.0 * sx)
            ins_y = max(3.0, 5.0 * lay["hand_scale"])
            cv.create_rectangle(x1 + ins_x, y1 + ins_y, x2 - ins_x, y2 - ins_y, outline=inner_col, width=1)

        if is_up or is_matched:
            draw_satanic_sigil(cv, sigil_id, cx, cy, radius=lay["sigil_radius"], sx=sx)
        else:
            if sx > 0.42:
                r_orb = lay["sigil_radius"] * 0.56
                cv.create_oval(cx - r_orb * sx, cy - r_orb, cx + r_orb * sx, cy + r_orb, outline="#7F1D1D", width=1.4)
                fsize = max(10, int(round(lay["sigil_radius"] * 0.58)))
                cv.create_text(cx, cy, text="⛧", fill=ACCENT_RED, font=("Segoe UI", fsize))

    def _compute_nightmare_focus(self):
        lay = self.layout
        cx_mid = lay["w"] / 2.0
        cy_mid = lay["h"] / 2.0 - 8.0 * lay["hand_scale"]
        core_r = lay["light_core_r"]
        outer_r = lay["light_outer_r"]

        if self.phase in ("EMERGE", "SHUFFLE", "DEAL"):
            target_x = self.pointer_x * 0.35 + cx_mid * 0.65
            target_y = self.pointer_y * 0.35 + cy_mid * 0.65
            return target_x, target_y, core_r * 1.45, outer_r * 1.45

        if self.hovered_idx is not None and self.pointer_active:
            card = self.cards[self.hovered_idx]
            tx = card["x"] * 0.78 + self.pointer_x * 0.22
            ty = card["y"] * 0.78 + self.pointer_y * 0.22
            return tx, ty, core_r + 6.0, outer_r + 8.0

        return self.pointer_x, self.pointer_y, core_r, outer_r

    def _anim_loop(self):
        if not self.running or not self.winfo_exists():
            return

        now = time.time()
        elapsed = now - self.phase_start
        cv = self.board_canvas
        lay = self.layout
        w, h = lay["w"], lay["h"]
        sc = lay["hand_scale"]

        cv.delete("all")
        if self.bg_photo is not None:
            cv.create_image(0, 0, anchor="nw", image=self.bg_photo)
        draw_hellscape_details(cv, w, h, fire_tick=now)

        if random.random() < 0.45:
            self._spawn_ember(random.uniform(w * 0.06, w * 0.94), h - 18 * sc)
        self._update_embers(0.024)

        cx_mid, cy_mid = w / 2.0, h / 2.0 - 8.0 * sc

        if self.phase == "EMERGE":
            emerge_dur = 0.70
            t = min(1.0, elapsed / emerge_dur)
            e = ease_out_cubic(t)

            for i, c in enumerate(self.cards):
                c["x"] = cx_mid
                c["y"] = cy_mid - i * 0.45 * sc
                self._draw_single_card(c)

            reach = (w * 0.48) * (1.0 - e)
            wrist_tilt = -22.0 * (1.0 - e) + 6.0 * math.sin(t * math.pi)
            open_fingers = (0.15, 0.1, 0.15, 0.25)
            draw_demon_hand(cv, "left", cx_mid - 58 * sc - reach, cy_mid - 5 * sc,
                            scale=sc, wrist_angle=wrist_tilt, finger_phases=open_fingers, thumb_flex=0.1)
            draw_demon_hand(cv, "right", cx_mid + 58 * sc + reach, cy_mid + 5 * sc,
                            scale=sc, wrist_angle=wrist_tilt, finger_phases=open_fingers, thumb_flex=0.1)

            if random.random() < 0.8:
                self._spawn_ember(cx_mid - 58 * sc - reach * 0.5, cy_mid, burst=True)
                self._spawn_ember(cx_mid + 58 * sc + reach * 0.5, cy_mid, burst=True)

            if t >= 1.0:
                self._set_phase("SHUFFLE")

        elif self.phase == "SHUFFLE":
            shuffle_dur = 2.05
            if elapsed >= shuffle_dur:
                self._set_phase("DEAL")
            else:
                cycles = 3.0
                prog = (elapsed / shuffle_dur) * cycles
                sub = prog % 1.0
                split = math.sin(min(1.0, sub / 0.55) * math.pi)
                cascade_t = max(0.0, (sub - 0.45) / 0.55)

                if random.random() < 0.85:
                    self._spawn_ember(cx_mid + random.uniform(-40, 40) * sc, cy_mid - 12 * sc)

                for i, c in enumerate(self.cards):
                    is_left = (i % 2 == 0)
                    s_dir = -1.0 if is_left else 1.0
                    rank = (i // 2) / 10.0

                    drop_progress = max(0.0, min(1.0, (cascade_t * 1.45) - (1.0 - rank) * 0.45))
                    active_split = split * (1.0 - ease_out_cubic(drop_progress))
                    arch_lift = math.sin(active_split * math.pi * 0.5) * (15.0 + rank * 18.0) * sc

                    c["x"] = cx_mid + s_dir * (68.0 * sc * active_split)
                    c["y"] = cy_mid - (i % 10) * 1.0 * sc - arch_lift
                    self._draw_single_card(c)

                orbit_x = math.sin(sub * 2.0 * math.pi) * 14.0 * sc
                orbit_y = math.cos(sub * 2.0 * math.pi) * 16.0 * sc
                wrist_wobble = math.sin(sub * 2.0 * math.pi) * 14.0

                f_left = tuple(0.35 + 0.55 * abs(math.sin(prog * math.pi * 2.0 - k * 0.55)) for k in range(4))
                f_right = tuple(0.35 + 0.55 * abs(math.cos(prog * math.pi * 2.0 - k * 0.55)) for k in range(4))

                left_hx = cx_mid - (58 + 64 * split) * sc + orbit_x
                right_hx = cx_mid + (58 + 64 * split) * sc - orbit_x
                draw_demon_hand(cv, "left", left_hx, cy_mid - 5 * sc + orbit_y,
                                scale=sc, wrist_angle=wrist_wobble, finger_phases=f_left, thumb_flex=0.65)
                draw_demon_hand(cv, "right", right_hx, cy_mid + 5 * sc - orbit_y,
                                scale=sc, wrist_angle=-wrist_wobble, finger_phases=f_right, thumb_flex=0.65)

        elif self.phase == "DEAL":
            deal_card_dur = 0.30
            all_done = True
            active_card = None

            for c in self.cards:
                t_local = (elapsed - c["deal_delay"]) / deal_card_dur
                if t_local <= 0.0:
                    all_done = False
                    c["x"] = cx_mid
                    c["y"] = cy_mid - (19 - c["idx"]) * 0.45 * sc
                elif t_local < 1.0:
                    all_done = False
                    e = ease_out_cubic(t_local)
                    arc_lift = math.sin(t_local * math.pi) * 28.0 * sc
                    c["x"] = cx_mid + (c["target_x"] - cx_mid) * e
                    c["y"] = cy_mid + (c["target_y"] - cy_mid) * e - arc_lift
                    active_card = c
                else:
                    c["x"] = c["target_x"]
                    c["y"] = c["target_y"]

            for c in self.cards:
                if c is not active_card:
                    self._draw_single_card(c)
            if active_card is not None:
                self._draw_single_card(active_card)
                if random.random() < 0.65:
                    self._spawn_ember(active_card["x"], active_card["y"])

            retract = ease_in_out_sine(max(0.0, (elapsed - 0.85) / 0.42))
            aim_x = active_card["x"] if active_card else cx_mid
            aim_y = active_card["y"] if active_card else cy_mid
            flick = abs(math.sin(elapsed * 26.0))

            draw_demon_hand(
                cv, "left",
                cx_mid - 62 * sc - retract * (w * 0.55), cy_mid,
                scale=sc, wrist_angle=-6.0,
                finger_phases=(0.75, 0.8, 0.8, 0.75),
                thumb_flex=0.7
            )
            draw_demon_hand(
                cv, "right",
                (cx_mid + 56 * sc) + (aim_x - cx_mid) * 0.28 + retract * (w * 0.55),
                cy_mid + (aim_y - cy_mid) * 0.25,
                scale=sc, wrist_angle=(aim_y - cy_mid) * 0.08,
                finger_phases=(flick, flick * 0.8, 0.3, 0.2),
                thumb_flex=0.4
            )

            if all_done and elapsed >= 1.28:
                self._set_phase("PEEK_FLIP_OPEN")

        elif self.phase == "PEEK_FLIP_OPEN":
            flip_dur = 0.28
            t = min(1.0, elapsed / flip_dur)
            for c in self.cards:
                if t < 0.5:
                    c["face_up"] = False
                    c["flip_scale"] = 1.0 - (t * 2.0)
                else:
                    c["face_up"] = True
                    c["flip_scale"] = (t - 0.5) * 2.0
                self._draw_single_card(c)
            if t >= 1.0:
                self._set_phase("PEEK")

        elif self.phase == "PEEK":
            rem_peek = max(0.0, PEEK_DURATION - elapsed)
            self.timer_label.config(text=f"👁️ {rem_peek:03.1f}s", fg=ACCENT_GOLD)
            for c in self.cards:
                self._draw_single_card(c)
            if rem_peek <= 0.0:
                self._set_phase("PEEK_FLIP_CLOSE")

        elif self.phase == "PEEK_FLIP_CLOSE":
            flip_dur = 0.28
            t = min(1.0, elapsed / flip_dur)
            for c in self.cards:
                if t < 0.5:
                    c["face_up"] = True
                    c["flip_scale"] = 1.0 - (t * 2.0)
                else:
                    c["face_up"] = False
                    c["flip_scale"] = (t - 0.5) * 2.0
                self._draw_single_card(c)
            if t >= 1.0:
                self._set_phase("PLAY")

        elif self.phase == "PLAY":
            for c in self.cards:
                self._draw_single_card(c)

            rem = max(0.0, self.end_time - now)
            color = ACCENT_RED if rem <= 10.0 else ACCENT_GOLD
            self.timer_label.config(text=f"🔥 {rem:04.1f}s", fg=color)

            if rem <= 10.0 and random.random() < 0.7:
                self._spawn_ember(random.uniform(w * 0.05, w * 0.95), h - 14 * sc, burst=True)

            tb_w = self.time_bar.winfo_width() or w
            self.time_bar.delete("all")
            fill_w = int(tb_w * (rem / GAME_DURATION))
            self.time_bar.create_rectangle(0, 0, fill_w, 6, fill=color, outline="")

            if rem <= 0.0:
                self.phase = "OVER"
                self.running = False
                self._apply_nightmare_overlay(now)
                self._show_gameover(victory=False, time_bonus=0)
                return

        elif self.phase == "OVER":
            for c in self.cards:
                self._draw_single_card(c)
            return

        for e in self.embers:
            r = e["size"] * e["life"] * 0.5
            cv.create_oval(e["x"] - r, e["y"] - r, e["x"] + r, e["y"] + r, fill=e["color"], outline="")

        self._apply_nightmare_overlay(now)
        self.loop_id = self.after(22, self._anim_loop)

    def _apply_nightmare_overlay(self, now: float):
        tx, ty, core_r, outer_r = self._compute_nightmare_focus()
        self.light_x += (tx - self.light_x) * 0.45
        self.light_y += (ty - self.light_y) * 0.45
        draw_nightmare_darkness(
            self.board_canvas,
            w=self.layout["w"],
            h=self.layout["h"],
            pointer_x=self.pointer_x,
            pointer_y=self.pointer_y,
            focus_x=self.light_x,
            focus_y=self.light_y,
            core_r=core_r,
            outer_r=outer_r,
            pointer_active=self.pointer_active,
            pulse_tick=now,
        )

    def _handle_card_select(self):
        if not self.running or self.phase != "PLAY" or self.busy:
            return

        clicked_idx = self.hovered_idx
        if clicked_idx is None:
            return

        card = self.cards[clicked_idx]
        if card["matched"] or card["face_up"]:
            return

        card["face_up"] = True
        card["flip_scale"] = 1.0
        self.flipped.append(clicked_idx)

        if len(self.flipped) == 2:
            self.busy = True
            self.moves += 1
            i1, i2 = self.flipped
            s1, s2 = self.deck[i1], self.deck[i2]

            if s1 == s2:
                self.cards[i1]["matched"] = True
                self.cards[i2]["matched"] = True
                self.matches += 1
                self.combo += 1
                base_pts = 30 + (self.combo - 1) * 10
                gained = int(round(base_pts * SCORE_MULTIPLIER))
                self.score += gained
                bonus_sec = 3.0
                self.end_time = min(time.time() + GAME_DURATION, self.end_time + bonus_sec)

                for _ in range(12):
                    self._spawn_ember(self.cards[i1]["x"], self.cards[i1]["y"], burst=True)
                    self._spawn_ember(self.cards[i2]["x"], self.cards[i2]["y"], burst=True)

                self.info_title.config(
                    text=f"✅ COCOK! (+{gained} Poin • +{bonus_sec:.1f}s • Combo {self.combo}x)",
                    fg=ACCENT_GREEN
                )
                self.info_desc.config(
                    text=f"Tersisa {10 - self.matches} pasang lagi pada Ronde #{self.round_count}!",
                    fg=TEXT_PRIMARY
                )

                self.flipped = []
                self.busy = False
                self._update_hud()

                if self.matches == 10:
                    self.phase = "OVER"
                    self.running = False
                    rem_bonus = int(max(0.0, self.end_time - time.time()) * 15)
                    self.score += rem_bonus
                    self.after(400, lambda: self._show_gameover(victory=True, time_bonus=rem_bonus))
            else:
                self.combo = 0
                self._update_hud()
                self.info_title.config(text="❌ TIDAK COCOK — Ingat posisi simbol!", fg=ACCENT_RED)
                self.after(480, lambda: self._hide_pair(i1, i2))

    def _hide_pair(self, i1: int, i2: int):
        if not self.winfo_exists():
            return
        self.cards[i1]["face_up"] = False
        self.cards[i2]["face_up"] = False
        self.flipped = []
        self.busy = False

    def _update_hud(self):
        self.status_label.config(text=f"Cocok: {self.matches}/10 | Langkah: {self.moves} | Skor: {self.score}")

    def _show_gameover(self, victory: bool, time_bonus: int):
        if self.on_game_over:
            self.on_game_over({
                "game": "memory_satanic_nightmare_universal",
                "mode": "nightmare",
                "round": self.round_count,
                "score": self.score,
                "matches": self.matches,
                "moves": self.moves,
                "victory": victory,
            })

        is_mobile_narrow = self.layout["w"] < 520
        pad_x = 18 if is_mobile_narrow else 34
        pad_y = 18 if is_mobile_narrow else 26
        head_font = 15 if is_mobile_narrow else 19
        body_font = 10 if is_mobile_narrow else 12

        overlay = tk.Frame(self, bg=BG_PANEL, padx=pad_x, pady=pad_y, highlightbackground=ACCENT_PURPLE, highlightthickness=2)
        overlay.place(relx=0.5, rely=0.52, anchor="center")
        self.overlay_frame = overlay

        heading = "🌑 MENAKLUKKAN NIGHTMARE!" if victory else "⏱️ WAKTU HABIS!"
        h_color = ACCENT_GREEN if victory else ACCENT_RED

        tk.Label(overlay, text=heading, font=("Segoe UI", head_font, "bold"), fg=h_color, bg=BG_PANEL).pack()
        bonus_line = f"\nBonus Sisa Waktu: +{time_bonus} Poin" if victory else ""
        tk.Label(
            overlay,
            text=f"🏆 {self.score} POIN{bonus_line}",
            font=("Segoe UI", body_font), fg=TEXT_PRIMARY, bg=BG_PANEL, justify=tk.CENTER
        ).pack(pady=(12, 12))

        row = tk.Frame(overlay, bg=BG_PANEL)
        row.pack()

        tk.Button(
            row, text="🔄 MAIN LAGI (SEGEL BARU)", font=("Segoe UI", 10, "bold"),
            fg="#050207", bg=ACCENT_GOLD, relief=tk.FLAT, cursor="hand2",
            padx=14, pady=7, command=self.start_round
        ).pack(side=tk.LEFT, padx=5)

        if self.on_back:
            tk.Button(
                row, text="🏠 KEMBALI", font=("Segoe UI", 10, "bold"),
                fg=TEXT_PRIMARY, bg="#2A0E1B", relief=tk.FLAT, cursor="hand2",
                padx=14, pady=7, command=self._handle_back
            ).pack(side=tk.LEFT, padx=5)

    def _handle_back(self):
        self.running = False
        if self.loop_id:
            self.after_cancel(self.loop_id)
            self.loop_id = None
        if self.on_back:
            self.on_back()


# Alias kompatibilitas
MemorySatanicFrame = MemorySatanicNightmareFrame


def start_game(parent=None, on_back=None, on_game_over=None):
    """Entry point Universal Mode Nightmare (otomatis menyesuaikan HP, Tablet, atau PC)."""
    if parent is not None:
        frame = MemorySatanicNightmareFrame(parent, on_back=on_back, on_game_over=on_game_over)
        frame.pack(fill=tk.BOTH, expand=True)
        return frame

    root = tk.Tk()
    root.title("🌑 Memory Card: Nightmare Abyss Universal")
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    if sw < 820 or sh < 620:
        root.geometry(f"{sw}x{sh}+0+0")
    else:
        w, h = min(940, int(sw * 0.82)), min(700, int(sh * 0.84))
        root.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")
    root.configure(bg=BG_ABYSS)
    frame = MemorySatanicNightmareFrame(root, on_game_over=on_game_over)
    frame.pack(fill=tk.BOTH, expand=True)
    root.mainloop()
    return frame


if __name__ == "__main__":
    start_game()
