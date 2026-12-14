"""
==============================================================================
  TEBAK BRAND — Jungle Interactive Edition (Timer 45 Detik • Self-Contained)
  - Desain antarmuka minimalis bertema Hutan Tropis (Jungle) dengan animasi
    dedaunan gugur, sulur bergoyang, dan kupu-kupu hutan.
  - Elemen interaktif bertema Jungle:
      * Monyet Bergelantungan (kiri): klik untuk membuatnya berayun, bersuara,
        dan melempar pisang emas interaktif (+5 poin bonus saat bermain!).
      * Singa Penjaga Hutan (kanan): klik untuk mendengar aumannya & memicu
        "Semangat Raja Hutan" (+3 detik bonus waktu saat bermain, dgn cooldown).
      * Kupu-kupu Tropis: klik saat terbang melintas untuk efek kilau hutan.
  - Seluruh 8 gambar logo brand tertanam langsung di dalam file.
==============================================================================

CARA MENJALANKAN:
1. Pastikan Python 3 dan Pygame sudah terinstal:
       pip install pygame
2. Jalankan langsung:
       python tebak_brand_game_jungle.py
"""

import array
import base64
import difflib
import io
import math
import random
import sys
import unicodedata

import pygame


# ============================================================================
# KONFIGURASI PERMAINAN
# ============================================================================
GAME_DURATION = 45.0  # Durasi total permainan (detik)
MAX_LIVES = 3

LEVELS = [
    {
        "id": 1,
        "key": "brand_1",
        "answer": "PEPSI",
        "accepted": ["PEPSI", "PEPSI COLA", "PEPSICOLA"],
    },
    {
        "id": 2,
        "key": "brand_2",
        "answer": "LEGO",
        "accepted": ["LEGO"],
    },
    {
        "id": 3,
        "key": "brand_3",
        "answer": "CHUPA CHUPS",
        "accepted": ["CHUPA CHUPS", "CHUPACHUPS", "CHUPA CHUP", "CHUPACHUP"],
    },
    {
        "id": 4,
        "key": "brand_4",
        "answer": "SPOTIFY",
        "accepted": ["SPOTIFY"],
    },
    {
        "id": 5,
        "key": "brand_5",
        "answer": "WHATSAPP",
        "accepted": ["WHATSAPP", "WHATS APP", "WHAT'S APP", "WA"],
    },
    {
        "id": 6,
        "key": "brand_6",
        "answer": "BURGER KING",
        "accepted": ["BURGER KING", "BURGERKING", "BK"],
    },
    {
        "id": 7,
        "key": "brand_7",
        "answer": "NESCAFE",
        "accepted": ["NESCAFE", "NESCAFÉ", "NES CAFE"],
    },
    {
        "id": 8,
        "key": "brand_8",
        "answer": "MCDONALD'S",
        "accepted": [
            "MCDONALD'S",
            "MCDONALDS",
            "MCDONALD",
            "MC DONALD'S",
            "MC DONALDS",
            "MC DONALD",
            "MCD",
        ],
    },
]


# ============================================================================
# PALET WARNA & KONSTANTA TAMPILAN (Jungle Interactive Theme)
# ============================================================================
WIDTH, HEIGHT = 800, 660
FPS = 60
TITLE = "Tebak Brand — Jungle Edition"

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (180, 180, 180)

JUNGLE_THEME = {
    "background": (225, 240, 215),
    "empty": (195, 220, 180),
    "text": (45, 80, 45),
}

BG = JUNGLE_THEME["background"]
SURFACE = WHITE
SURFACE_SUBTLE = JUNGLE_THEME["empty"]
BORDER = (162, 196, 148)
BORDER_FOCUS = (58, 126, 62)

TEXT_PRIMARY = JUNGLE_THEME["text"]
TEXT_SECONDARY = (86, 122, 78)
TEXT_LIGHT = GRAY

ACCENT = (52, 132, 58)
ACCENT_HOVER = (37, 102, 42)
SUCCESS = (24, 148, 86)
SUCCESS_SOFT = (224, 246, 230)
WARNING = (212, 130, 16)
WARNING_SOFT = (254, 243, 206)
DANGER = (212, 56, 56)
DANGER_SOFT = (252, 226, 226)
GOLD = (238, 184, 34)
GOLD_SOFT = (255, 247, 214)

# Palet dedaunan tropis lembut untuk animasi latar belakang
LEAF_PALETTE = [
    (118, 174, 104),  # Fern Green
    (144, 194, 122),  # Sage Leaf
    (92, 148, 82),    # Moss Green
    (168, 206, 134),  # Bamboo Shoot
    (186, 204, 114),  # Sunlit Olive
    (74, 132, 76),    # Canopy Green
    (220, 194, 104),  # Golden Leaf
]


# ============================================================================
# AUDIO PROSEDURAL RINGAN (Termasuk efek suara Monyet, Singa & Hutan)
# ============================================================================
class SoundFX:
    """Efek suara prosedural yang dibangkitkan langsung di memori."""

    def __init__(self):
        self.enabled = False
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.enabled = True
            self.sounds["click"] = self._make_tone([(540.0, 0.035)], volume=0.12)
            self.sounds["correct"] = self._make_tone(
                [(523.25, 0.07), (659.25, 0.07), (783.99, 0.12)], volume=0.20
            )
            self.sounds["wrong"] = self._make_tone(
                [(210.0, 0.09), (165.0, 0.13)], volume=0.18, wave="saw"
            )
            self.sounds["tick"] = self._make_tone([(880.0, 0.04)], volume=0.14)
            self.sounds["timeup"] = self._make_tone(
                [(330.0, 0.12), (261.63, 0.12), (196.0, 0.24)], volume=0.22, wave="saw"
            )
            self.sounds["win"] = self._make_tone(
                [(523.25, 0.08), (659.25, 0.08), (783.99, 0.08), (1046.5, 0.22)],
                volume=0.22,
            )
            self.sounds["monkey"] = self._make_monkey_sound()
            self.sounds["roar"] = self._make_lion_roar()
            self.sounds["banana"] = self._make_tone(
                [(698.46, 0.05), (880.0, 0.06), (1174.66, 0.10)], volume=0.17
            )
            self.sounds["flutter"] = self._make_tone(
                [(940.0, 0.03), (1180.0, 0.04)], volume=0.10
            )
        except Exception:
            self.enabled = False

    def _make_tone(self, notes, volume=0.20, wave="sine"):
        sample_rate = 22050
        samples = array.array("h")
        for freq, dur in notes:
            n_samples = int(sample_rate * dur)
            for i in range(n_samples):
                t = i / sample_rate
                env = min(1.0, i / 120.0) * min(1.0, (n_samples - i) / 260.0)
                if wave == "saw":
                    val = 2.0 * ((t * freq) % 1.0) - 1.0
                else:
                    val = math.sin(2.0 * math.pi * freq * t)
                samples.append(int(val * env * volume * 32767))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def _make_monkey_sound(self):
        """Efek suara 'uu-aa' ceria untuk Monyet."""
        sample_rate = 22050
        samples = array.array("h")
        chirps = [(420.0, 760.0, 0.10), (0.0, 0.0, 0.035), (560.0, 920.0, 0.13)]
        for f0, f1, dur in chirps:
            n_samples = int(sample_rate * dur)
            phase = 0.0
            for i in range(n_samples):
                if f0 <= 0:
                    samples.append(0)
                    continue
                p = i / max(1, n_samples)
                freq = f0 + (f1 - f0) * math.sin(p * math.pi)
                phase += 2.0 * math.pi * freq / sample_rate
                env = math.sin(p * math.pi)
                val = 0.75 * math.sin(phase) + 0.25 * math.sin(phase * 2.0)
                samples.append(int(val * env * 0.18 * 32767))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def _make_lion_roar(self):
        """Efek suara auman ramah berfrekuensi rendah untuk Singa."""
        sample_rate = 22050
        dur = 0.36
        n_samples = int(sample_rate * dur)
        samples = array.array("h")
        phase = 0.0
        for i in range(n_samples):
            p = i / n_samples
            freq = 148.0 - 52.0 * p + 12.0 * math.sin(2.0 * math.pi * 24.0 * (i / sample_rate))
            phase += 2.0 * math.pi * freq / sample_rate
            env = min(1.0, p / 0.14) * max(0.0, 1.0 - max(0.0, p - 0.35) / 0.65)
            saw = 2.0 * ((phase / (2.0 * math.pi)) % 1.0) - 1.0
            growl = 0.55 * math.sin(phase) + 0.35 * saw + 0.10 * random.uniform(-1.0, 1.0)
            samples.append(int(growl * env * 0.20 * 32767))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name):
        if self.enabled and name in self.sounds:
            try:
                self.sounds[name].play()
            except Exception:
                pass


# ============================================================================
# ANIMASI LATAR BELAKANG: DEDAUNAN HUTAN BERJATUHAN
# ============================================================================
class FallingLeaf:
    """Partikel dedaunan tropis halus melayang di latar belakang."""

    def __init__(self, initial_spread=True):
        self.kind = random.choice(["oval", "tropical", "monstera", "sprout"])
        self.color = random.choice(LEAF_PALETTE)
        self.size = random.randint(15, 25)
        self.alpha = random.randint(105, 160)
        self.base_surface = self._build_leaf_surface()
        self.reset(initial_spread=initial_spread)

    def _build_leaf_surface(self):
        s = self.size
        pad = int(s * 0.9)
        w = s * 2 + pad
        h = s * 2 + pad
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2
        r, g, b = self.color
        a = self.alpha
        fill = (r, g, b, a)
        vein = (min(255, r + 35), min(255, g + 35), min(255, b + 25), min(220, a + 40))
        dark = (max(0, r - 35), max(0, g - 35), max(0, b - 25), a)

        if self.kind == "oval":
            pts = [
                (cx, cy - int(s * 0.78)),
                (cx + int(s * 0.45), cy - int(s * 0.2)),
                (cx + int(s * 0.35), cy + int(s * 0.42)),
                (cx, cy + int(s * 0.72)),
                (cx - int(s * 0.35), cy + int(s * 0.42)),
                (cx - int(s * 0.45), cy - int(s * 0.2)),
            ]
            pygame.draw.polygon(surf, fill, pts)
            pygame.draw.line(surf, vein, (cx, cy - int(s * 0.65)), (cx, cy + int(s * 0.85)), 2)

        elif self.kind == "tropical":
            body = pygame.Rect(cx - int(s * 0.36), cy - int(s * 0.7), int(s * 0.72), int(s * 1.4))
            pygame.draw.ellipse(surf, fill, body)
            pygame.draw.line(surf, vein, (cx, cy - int(s * 0.62)), (cx, cy + int(s * 0.85)), 2)
            for dy in (-int(s * 0.25), int(s * 0.1)):
                pygame.draw.line(surf, vein, (cx, cy + dy), (cx - int(s * 0.26), cy + dy - 5), 1)
                pygame.draw.line(surf, vein, (cx, cy + dy), (cx + int(s * 0.26), cy + dy - 5), 1)

        elif self.kind == "monstera":
            rad = int(s * 0.56)
            pygame.draw.circle(surf, fill, (cx, cy), rad)
            pygame.draw.polygon(
                surf,
                fill,
                [(cx - rad + 2, cy + 2), (cx + rad - 2, cy + 2), (cx, cy + int(rad * 1.35))],
            )
            pygame.draw.line(surf, (*BG, 210), (cx - rad, cy - 2), (cx - 4, cy + 2), 3)
            pygame.draw.line(surf, (*BG, 210), (cx + rad, cy - 2), (cx + 4, cy + 2), 3)
            pygame.draw.line(surf, vein, (cx, cy - rad + 3), (cx, cy + int(rad * 1.15)), 2)

        else:
            r_l = pygame.Rect(cx - int(s * 0.55), cy - int(s * 0.35), int(s * 0.58), int(s * 0.36))
            r_r = pygame.Rect(cx - int(s * 0.03), cy - int(s * 0.45), int(s * 0.58), int(s * 0.36))
            pygame.draw.ellipse(surf, fill, r_l)
            pygame.draw.ellipse(surf, dark, r_r)
            pygame.draw.line(surf, dark, (cx, cy - 2), (cx, cy + int(s * 0.62)), 2)

        return surf

    def reset(self, initial_spread=False):
        self.x = random.uniform(20, WIDTH - 20)
        if initial_spread:
            self.y = random.uniform(-HEIGHT, HEIGHT)
        else:
            self.y = random.uniform(-85, -25)
        self.vy = random.uniform(26.0, 68.0)
        self.sway_amp = random.uniform(14.0, 32.0)
        self.sway_freq = random.uniform(0.9, 1.9)
        self.sway_phase = random.uniform(0, 2 * math.pi)
        self.angle = random.uniform(0, 360)
        self.rot_speed = random.uniform(-42.0, 42.0)
        self.t = random.uniform(0, 10.0)

    def update(self, dt):
        self.t += dt
        self.y += self.vy * dt
        self.angle = (self.angle + self.rot_speed * dt) % 360
        if self.y > HEIGHT + 50:
            self.reset(initial_spread=False)

    def draw(self, surface):
        draw_x = self.x + math.sin(self.t * self.sway_freq + self.sway_phase) * self.sway_amp
        rotated = pygame.transform.rotate(self.base_surface, self.angle)
        surface.blit(rotated, rotated.get_rect(center=(int(draw_x), int(self.y))))


# ============================================================================
# TEKS MELAYANG & PARTIKEL EFEK HUTAN
# ============================================================================
class FloatingText:
    """Teks notifikasi singkat yang melayang naik (misal +5 pts, +3 dtk)."""

    def __init__(self, x, y, text, color, font):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.font = font
        self.life = 1.15
        self.max_life = 1.15

    def update(self, dt):
        self.y -= 38.0 * dt
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int(255 * (self.life / self.max_life))))
        lbl = self.font.render(self.text, True, self.color)
        lbl.set_alpha(alpha)
        surface.blit(lbl, lbl.get_rect(center=(int(self.x), int(self.y))))


class Particle:
    def __init__(self, x, y, palette=None):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2.0, 6.2)
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - random.uniform(1.0, 3.2)
        self.gravity = 0.17
        self.size = random.randint(4, 8)
        self.life = random.randint(28, 56)
        self.max_life = self.life
        colors = palette or [SUCCESS, ACCENT, GOLD, (124, 188, 96), (242, 166, 56)]
        self.color = random.choice(colors)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.vx *= 0.98
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int(235 * (self.life / self.max_life))))
        dot = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.circle(dot, (*self.color, alpha), (self.size // 2, self.size // 2), self.size // 2)
        surface.blit(dot, (int(self.x), int(self.y)))


# ============================================================================
# ELEMEN INTERAKTIF 1: PISANG EMAS (DILEMPAR OLEH MONYET)
# ============================================================================
class GoldenBanana:
    """Pisang emas melambung yang dilempar Monyet dan bisa diklik pemain."""

    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(45.0, 88.0)
        self.vy = random.uniform(-230.0, -180.0)
        self.gravity = 380.0
        self.angle = random.uniform(0, 360)
        self.rot_speed = random.uniform(180.0, 320.0)
        self.radius = 20
        self.alive = True
        self.life = 2.6

    def update(self, dt):
        self.life -= dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.angle = (self.angle + self.rot_speed * dt) % 360
        if self.y > HEIGHT + 40 or self.life <= 0:
            self.alive = False

    def hit_test(self, pos):
        return math.hypot(pos[0] - self.x, pos[1] - self.y) <= self.radius + 10

    def draw(self, surface):
        if not self.alive:
            return
        surf = pygame.Surface((46, 46), pygame.SRCALPHA)
        pygame.draw.circle(surf, (255, 232, 110, 75), (23, 23), 20)
        pygame.draw.arc(surf, (246, 200, 32), (8, 8, 28, 30), math.radians(200), math.radians(355), 8)
        pygame.draw.arc(surf, (255, 232, 110), (10, 10, 24, 26), math.radians(210), math.radians(345), 3)
        pygame.draw.circle(surf, (112, 74, 34), (11, 25), 3)
        pygame.draw.circle(surf, (112, 74, 34), (34, 24), 2)
        rot = pygame.transform.rotate(surf, self.angle)
        surface.blit(rot, rot.get_rect(center=(int(self.x), int(self.y))))


# ============================================================================
# ELEMEN INTERAKTIF 2: MONYET BERGELANTUNGAN DI SULUR (SISI KIRI)
# ============================================================================
class InteractiveMonkey:
    """Monyet ceria bergelantungan di sulur kiri. Klik untuk berinteraksi!"""

    QUIPS = [
        "Uuu-aaa!",
        "Tangkap pisangnya!",
        "Fokus ya!",
        "Hebat nih!",
        "Hutan bersorak!",
    ]

    def __init__(self, anchor_x=108, anchor_y=70, vine_len=146):
        self.anchor_x = anchor_x
        self.anchor_y = anchor_y
        self.vine_len = vine_len
        self.t = 0.0
        self.swing_angle = 0.0
        self.swing_boost = 0.0
        self.mood = "idle"
        self.mood_timer = 0.0
        self.speech = ""
        self.speech_timer = 0.0
        self.blink_timer = random.uniform(2.0, 4.5)
        self.blinking = False
        self.hovered = False
        self.cooldown = 0.0
        self.pos = (anchor_x, anchor_y + vine_len + 36)

    def set_mood(self, mood, duration=1.8, speech=""):
        self.mood = mood
        self.mood_timer = duration
        if speech:
            self.speech = speech
            self.speech_timer = duration

    def update(self, dt, mouse_pos):
        self.t += dt
        if self.swing_boost > 0:
            self.swing_boost = max(0.0, self.swing_boost - dt * 1.35)
        if self.cooldown > 0:
            self.cooldown = max(0.0, self.cooldown - dt)
        if self.mood_timer > 0:
            self.mood_timer = max(0.0, self.mood_timer - dt)
            if self.mood_timer == 0:
                self.mood = "idle"
        if self.speech_timer > 0:
            self.speech_timer = max(0.0, self.speech_timer - dt)
            if self.speech_timer == 0:
                self.speech = ""

        self.blink_timer -= dt
        if self.blink_timer <= 0:
            if not self.blinking:
                self.blinking = True
                self.blink_timer = 0.13
            else:
                self.blinking = False
                self.blink_timer = random.uniform(2.4, 5.0)

        amp = 0.13 + self.swing_boost * 0.34
        speed = 2.0 + self.swing_boost * 3.8
        self.swing_angle = math.sin(self.t * speed) * amp

        end_x = self.anchor_x + math.sin(self.swing_angle) * self.vine_len
        end_y = self.anchor_y + math.cos(self.swing_angle) * self.vine_len
        self.pos = (end_x, end_y + 34)
        self.hovered = self.hit_test(mouse_pos)

    def hit_test(self, pos):
        return math.hypot(pos[0] - self.pos[0], pos[1] - self.pos[1]) <= 46

    def interact(self, is_playing):
        """Dipicu saat Monyet diklik. Mengembalikan True jika melempar pisang bonus."""
        self.swing_boost = 1.0
        self.set_mood("excited", 1.7, random.choice(self.QUIPS))
        if is_playing and self.cooldown <= 0:
            self.cooldown = 6.5
            return True
        return False

    def draw(self, surface, font_small):
        cx, cy = int(self.pos[0]), int(self.pos[1])
        hand_x = int(self.anchor_x + math.sin(self.swing_angle) * self.vine_len)
        hand_y = int(self.anchor_y + math.cos(self.swing_angle) * self.vine_len)

        vine_color = (72, 134, 62)
        vine_leaf = (102, 168, 86)
        mid_x = (self.anchor_x + hand_x) // 2 + int(math.sin(self.t * 2.2) * 4)
        mid_y = (self.anchor_y + hand_y) // 2
        pygame.draw.lines(
            surface, vine_color, False, [(self.anchor_x, self.anchor_y), (mid_x, mid_y), (hand_x, hand_y)], 4
        )
        for frac, side in ((0.28, -1), (0.58, 1), (0.82, -1)):
            lx = int(self.anchor_x + (hand_x - self.anchor_x) * frac)
            ly = int(self.anchor_y + (hand_y - self.anchor_y) * frac)
            leaf_rect = pygame.Rect(lx + (4 if side > 0 else -18), ly - 5, 14, 9)
            pygame.draw.ellipse(surface, vine_leaf, leaf_rect)

        if self.hovered:
            ring = pygame.Surface((104, 104), pygame.SRCALPHA)
            pygame.draw.circle(ring, (*GOLD, 62), (52, 52), 48)
            pygame.draw.circle(ring, (*ACCENT, 140), (52, 52), 48, width=2)
            surface.blit(ring, (cx - 52, cy - 52))

        fur = (132, 82, 46)
        fur_dark = (104, 62, 34)
        skin = (232, 194, 148)

        tail_wave = int(math.sin(self.t * 3.8) * 6)
        tail_pts = [
            (cx - 14, cy + 28),
            (cx - 32, cy + 36 + tail_wave),
            (cx - 38, cy + 22 + tail_wave),
            (cx - 28, cy + 14 + tail_wave),
        ]
        pygame.draw.lines(surface, fur_dark, False, tail_pts, 5)

        pygame.draw.ellipse(surface, fur, (cx - 19, cy + 8, 38, 36))
        pygame.draw.ellipse(surface, skin, (cx - 11, cy + 16, 22, 22))
        pygame.draw.circle(surface, fur_dark, (cx - 11, cy + 44), 6)
        pygame.draw.circle(surface, fur_dark, (cx + 11, cy + 44), 6)

        pygame.draw.line(surface, fur_dark, (cx - 13, cy + 12), (hand_x - 3, hand_y), 7)
        pygame.draw.line(surface, fur_dark, (cx + 13, cy + 12), (hand_x + 3, hand_y), 7)
        pygame.draw.circle(surface, skin, (hand_x, hand_y), 6)

        pygame.draw.circle(surface, fur, (cx - 23, cy - 5), 9)
        pygame.draw.circle(surface, skin, (cx - 23, cy - 5), 5)
        pygame.draw.circle(surface, fur, (cx + 23, cy - 5), 9)
        pygame.draw.circle(surface, skin, (cx + 23, cy - 5), 5)

        pygame.draw.circle(surface, fur, (cx, cy - 6), 22)
        pygame.draw.circle(surface, skin, (cx - 7, cy - 8), 10)
        pygame.draw.circle(surface, skin, (cx + 7, cy - 8), 10)
        pygame.draw.ellipse(surface, skin, (cx - 16, cy - 6, 32, 20))
        pygame.draw.arc(surface, fur_dark, (cx - 7, cy - 32, 14, 14), 0.2, 2.7, 3)

        if self.blinking:
            pygame.draw.line(surface, BLACK, (cx - 10, cy - 9), (cx - 4, cy - 9), 2)
            pygame.draw.line(surface, BLACK, (cx + 4, cy - 9), (cx + 10, cy - 9), 2)
        elif self.mood in ("happy", "excited"):
            pygame.draw.arc(surface, BLACK, (cx - 11, cy - 13, 8, 8), 0.1, 3.0, 2)
            pygame.draw.arc(surface, BLACK, (cx + 3, cy - 13, 8, 8), 0.1, 3.0, 2)
        else:
            pygame.draw.circle(surface, BLACK, (cx - 7, cy - 9), 3)
            pygame.draw.circle(surface, BLACK, (cx + 7, cy - 9), 3)
            pygame.draw.circle(surface, WHITE, (cx - 6, cy - 10), 1)
            pygame.draw.circle(surface, WHITE, (cx + 8, cy - 10), 1)

        pygame.draw.circle(surface, fur_dark, (cx - 2, cy - 1), 1)
        pygame.draw.circle(surface, fur_dark, (cx + 2, cy - 1), 1)
        if self.mood == "surprised":
            pygame.draw.circle(surface, fur_dark, (cx, cy + 5), 4, width=2)
        elif self.mood in ("happy", "excited"):
            pygame.draw.arc(surface, fur_dark, (cx - 8, cy - 1, 16, 11), math.radians(190), math.radians(350), 2)
        else:
            pygame.draw.arc(surface, fur_dark, (cx - 6, cy, 12, 8), math.radians(200), math.radians(340), 2)

        if self.cooldown > 0:
            lbl = font_small.render(f"{math.ceil(self.cooldown)}s", True, TEXT_SECONDARY)
            surface.blit(lbl, lbl.get_rect(center=(cx, cy + 62)))

        if self.speech:
            self._draw_speech_bubble(surface, cx + 6, cy - 48, self.speech, font_small)

    def _draw_speech_bubble(self, surface, x, y, text, font):
        txt = font.render(text, True, TEXT_PRIMARY)
        pad_x, pad_y = 10, 5
        bw = txt.get_width() + pad_x * 2
        bh = txt.get_height() + pad_y * 2
        bx = max(12, min(WIDTH - bw - 12, x - bw // 2))
        by = max(76, y - bh)
        rect = pygame.Rect(bx, by, bw, bh)
        pygame.draw.rect(surface, SURFACE, rect, border_radius=10)
        pygame.draw.rect(surface, BORDER_FOCUS, rect, width=1, border_radius=10)
        surface.blit(txt, txt.get_rect(center=rect.center))


# ============================================================================
# ELEMEN INTERAKTIF 3: SINGA PENJAGA HUTAN (SISI KANAN)
# ============================================================================
class InteractiveLion:
    """Singa penjaga hutan di sisi kanan. Klik untuk auman & bonus semangat!"""

    ROAR_QUIPS = [
        "ROAAR!!",
        "Raja Hutan siap!",
        "Ayo semangat!",
        "Kamu pasti bisa!",
        "Grrr... mantap!",
    ]

    def __init__(self, cx=692, cy=352):
        self.cx = cx
        self.cy = cy
        self.t = 0.0
        self.roar_timer = 0.0
        self.mood = "idle"
        self.mood_timer = 0.0
        self.speech = ""
        self.speech_timer = 0.0
        self.blink_timer = random.uniform(2.2, 4.8)
        self.blinking = False
        self.hovered = False
        self.boost_cooldown = 0.0
        self.boosts_used = 0
        self.max_boosts = 2

    def reset_for_game(self):
        self.boost_cooldown = 0.0
        self.boosts_used = 0
        self.mood = "idle"
        self.mood_timer = 0.0
        self.speech = ""
        self.speech_timer = 0.0

    def set_mood(self, mood, duration=1.8, speech=""):
        self.mood = mood
        self.mood_timer = duration
        if speech:
            self.speech = speech
            self.speech_timer = duration

    def update(self, dt, mouse_pos, low_time=False):
        self.t += dt
        if self.roar_timer > 0:
            self.roar_timer = max(0.0, self.roar_timer - dt)
        if self.boost_cooldown > 0:
            self.boost_cooldown = max(0.0, self.boost_cooldown - dt)
        if self.mood_timer > 0:
            self.mood_timer = max(0.0, self.mood_timer - dt)
            if self.mood_timer == 0:
                self.mood = "alert" if low_time else "idle"
        elif low_time and self.mood == "idle":
            self.mood = "alert"
        elif not low_time and self.mood == "alert":
            self.mood = "idle"

        if self.speech_timer > 0:
            self.speech_timer = max(0.0, self.speech_timer - dt)
            if self.speech_timer == 0:
                self.speech = ""

        self.blink_timer -= dt
        if self.blink_timer <= 0:
            if not self.blinking:
                self.blinking = True
                self.blink_timer = 0.14
            else:
                self.blinking = False
                self.blink_timer = random.uniform(2.5, 5.2)

        self.hovered = self.hit_test(mouse_pos)

    def hit_test(self, pos):
        return math.hypot(pos[0] - self.cx, pos[1] - (self.cy - 4)) <= 50

    def interact(self, is_playing):
        """Dipicu saat Singa diklik. Mengembalikan True jika memberi bonus +3 detik."""
        self.roar_timer = 0.7
        if is_playing and self.boost_cooldown <= 0 and self.boosts_used < self.max_boosts:
            self.boost_cooldown = 12.0
            self.boosts_used += 1
            self.set_mood("roar", 1.8, "ROAAR! +3 detik!")
            return True
        self.set_mood("roar", 1.5, random.choice(self.ROAR_QUIPS))
        return False

    def draw(self, surface, font_small, is_playing=False):
        bob = math.sin(self.t * 2.4) * 2.2
        shake = random.randint(-2, 2) if self.roar_timer > 0.25 else 0
        cx = int(self.cx + shake)
        cy = int(self.cy + bob)

        mound_rect = pygame.Rect(self.cx - 52, self.cy + 36, 104, 24)
        pygame.draw.ellipse(surface, SURFACE_SUBTLE, mound_rect)
        pygame.draw.ellipse(surface, BORDER, mound_rect, width=1)
        for gx in (-38, -16, 22, 38):
            bx = self.cx + gx
            by = self.cy + 46
            pygame.draw.line(surface, ACCENT, (bx, by), (bx - 4, by - 9), 2)
            pygame.draw.line(surface, ACCENT, (bx, by), (bx + 3, by - 8), 2)

        if self.roar_timer > 0:
            prog = 1.0 - (self.roar_timer / 0.7)
            rad = int(42 + prog * 34)
            alpha = max(0, int(170 * (1.0 - prog)))
            aura = pygame.Surface((rad * 2 + 6, rad * 2 + 6), pygame.SRCALPHA)
            pygame.draw.circle(aura, (*GOLD, alpha), (rad + 3, rad + 3), rad, width=4)
            surface.blit(aura, (cx - rad - 3, cy - 10 - rad - 3))
        elif self.hovered:
            ring = pygame.Surface((110, 110), pygame.SRCALPHA)
            pygame.draw.circle(ring, (*GOLD, 58), (55, 55), 50)
            pygame.draw.circle(ring, (*WARNING, 145), (55, 55), 50, width=2)
            surface.blit(ring, (cx - 55, cy - 60))

        mane_col = (182, 104, 34)
        mane_dark = (148, 78, 22)
        body_col = (236, 186, 94)
        muzzle_col = (252, 226, 174)

        tail_dx = int(math.sin(self.t * 3.4) * 7)
        pygame.draw.lines(
            surface,
            body_col,
            False,
            [(cx + 22, cy + 28), (cx + 42, cy + 22 + tail_dx), (cx + 46, cy + 6 + tail_dx)],
            5,
        )
        pygame.draw.circle(surface, mane_col, (cx + 46, cy + 4 + tail_dx), 6)

        pygame.draw.ellipse(surface, body_col, (cx - 24, cy + 6, 48, 40))
        pygame.draw.ellipse(surface, muzzle_col, (cx - 13, cy + 16, 26, 26))
        pygame.draw.ellipse(surface, body_col, (cx - 22, cy + 34, 16, 12))
        pygame.draw.ellipse(surface, body_col, (cx + 6, cy + 34, 16, 12))

        head_y = cy - 12
        mane_expand = 3 if self.roar_timer > 0 else 0
        for i in range(12):
            ang = i * (2.0 * math.pi / 12.0) + self.t * 0.15
            mx = cx + int(math.cos(ang) * (25 + mane_expand))
            my = head_y + int(math.sin(ang) * (25 + mane_expand))
            pygame.draw.circle(surface, mane_col if i % 2 == 0 else mane_dark, (mx, my), 11 + mane_expand // 2)
        pygame.draw.circle(surface, mane_col, (cx, head_y), 27 + mane_expand)

        pygame.draw.circle(surface, body_col, (cx - 18, head_y - 16), 8)
        pygame.draw.circle(surface, muzzle_col, (cx - 18, head_y - 16), 4)
        pygame.draw.circle(surface, body_col, (cx + 18, head_y - 16), 8)
        pygame.draw.circle(surface, muzzle_col, (cx + 18, head_y - 16), 4)

        pygame.draw.circle(surface, body_col, (cx, head_y), 21)
        pygame.draw.circle(surface, muzzle_col, (cx - 6, head_y + 6), 8)
        pygame.draw.circle(surface, muzzle_col, (cx + 6, head_y + 6), 8)

        if self.blinking and self.mood != "roar":
            pygame.draw.line(surface, BLACK, (cx - 11, head_y - 4), (cx - 5, head_y - 4), 2)
            pygame.draw.line(surface, BLACK, (cx + 5, head_y - 4), (cx + 11, head_y - 4), 2)
        elif self.mood == "happy":
            pygame.draw.arc(surface, BLACK, (cx - 12, head_y - 8, 8, 8), 0.1, 3.0, 2)
            pygame.draw.arc(surface, BLACK, (cx + 4, head_y - 8, 8, 8), 0.1, 3.0, 2)
        else:
            pygame.draw.circle(surface, BLACK, (cx - 8, head_y - 4), 3)
            pygame.draw.circle(surface, BLACK, (cx + 8, head_y - 4), 3)
            pygame.draw.circle(surface, WHITE, (cx - 7, head_y - 5), 1)
            pygame.draw.circle(surface, WHITE, (cx + 9, head_y - 5), 1)
            if self.mood in ("alert", "roar"):
                pygame.draw.line(surface, mane_dark, (cx - 12, head_y - 10), (cx - 4, head_y - 7), 2)
                pygame.draw.line(surface, mane_dark, (cx + 12, head_y - 10), (cx + 4, head_y - 7), 2)

        pygame.draw.polygon(
            surface, (92, 48, 28), [(cx - 5, head_y + 2), (cx + 5, head_y + 2), (cx, head_y + 7)]
        )
        if self.mood == "roar":
            pygame.draw.ellipse(surface, (148, 36, 36), (cx - 7, head_y + 8, 14, 10))
            pygame.draw.polygon(surface, WHITE, [(cx - 4, head_y + 9), (cx - 2, head_y + 9), (cx - 3, head_y + 12)])
            pygame.draw.polygon(surface, WHITE, [(cx + 2, head_y + 9), (cx + 4, head_y + 9), (cx + 3, head_y + 12)])
        elif self.mood == "sad":
            pygame.draw.arc(surface, (92, 48, 28), (cx - 6, head_y + 9, 12, 7), 0.2, 2.9, 2)
        else:
            pygame.draw.line(surface, (92, 48, 28), (cx, head_y + 7), (cx, head_y + 10), 2)
            pygame.draw.arc(surface, (92, 48, 28), (cx - 7, head_y + 7, 7, 6), math.radians(190), math.radians(350), 2)
            pygame.draw.arc(surface, (92, 48, 28), (cx, head_y + 7, 7, 6), math.radians(190), math.radians(350), 2)

        for sy in (4, 8):
            pygame.draw.line(surface, mane_dark, (cx - 12, head_y + sy), (cx - 22, head_y + sy - 1), 1)
            pygame.draw.line(surface, mane_dark, (cx + 12, head_y + sy), (cx + 22, head_y + sy - 1), 1)

        rem = self.max_boosts - self.boosts_used
        if is_playing and self.boost_cooldown > 0:
            lbl = font_small.render(f"{math.ceil(self.boost_cooldown)}s", True, TEXT_SECONDARY)
            surface.blit(lbl, lbl.get_rect(center=(self.cx, self.cy + 72)))

        if self.speech:
            self._draw_speech_bubble(surface, cx - 6, head_y - 44, self.speech, font_small)

    def _draw_speech_bubble(self, surface, x, y, text, font):
        txt = font.render(text, True, TEXT_PRIMARY)
        pad_x, pad_y = 10, 5
        bw = txt.get_width() + pad_x * 2
        bh = txt.get_height() + pad_y * 2
        bx = max(12, min(WIDTH - bw - 12, x - bw // 2))
        by = max(76, y - bh)
        rect = pygame.Rect(bx, by, bw, bh)
        pygame.draw.rect(surface, SURFACE, rect, border_radius=10)
        pygame.draw.rect(surface, WARNING, rect, width=1, border_radius=10)
        surface.blit(txt, txt.get_rect(center=rect.center))


# ============================================================================
# ELEMEN INTERAKTIF 4: KUPU-KUPU TROPIS MELINTAS
# ============================================================================
class JungleButterfly:
    """Kupu-kupu tropis kecil yang terbang santai; klik untuk mengepak lebih cepat!"""

    def __init__(self):
        self.color = random.choice([(248, 174, 42), (76, 178, 214), (242, 126, 86), (236, 198, 52)])
        self.reset(random_x=True)

    def reset(self, random_x=False):
        self.dir = random.choice([-1, 1])
        self.x = random.uniform(40, WIDTH - 40) if random_x else (-24 if self.dir > 0 else WIDTH + 24)
        self.base_y = random.uniform(96, 210)
        self.y = self.base_y
        self.vx = random.uniform(34.0, 58.0) * self.dir
        self.t = random.uniform(0, 6.28)
        self.boost = 0.0

    def update(self, dt):
        self.t += dt * (11.0 + self.boost * 12.0)
        if self.boost > 0:
            self.boost = max(0.0, self.boost - dt * 1.4)
        speed_mul = 1.0 + self.boost * 2.2
        self.x += self.vx * speed_mul * dt
        self.y = self.base_y + math.sin(self.t * 0.28) * 18.0
        if (self.dir > 0 and self.x > WIDTH + 35) or (self.dir < 0 and self.x < -35):
            self.reset(random_x=False)

    def hit_test(self, pos):
        return math.hypot(pos[0] - self.x, pos[1] - self.y) <= 20

    def flutter_away(self):
        self.boost = 1.0
        self.dir *= -1
        self.vx = abs(self.vx) * self.dir

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)
        flap = max(3, int(abs(math.sin(self.t)) * 10))
        wing_a = (self.color[0], self.color[1], self.color[2])
        wing_b = (min(255, self.color[0] + 30), min(255, self.color[1] + 30), min(255, self.color[2] + 30))
        pygame.draw.ellipse(surface, wing_a, (cx - flap - 2, cy - 8, flap + 2, 10))
        pygame.draw.ellipse(surface, wing_a, (cx, cy - 8, flap + 2, 10))
        pygame.draw.ellipse(surface, wing_b, (cx - max(2, flap - 2) - 1, cy, max(2, flap - 2) + 1, 7))
        pygame.draw.ellipse(surface, wing_b, (cx, cy, max(2, flap - 2) + 1, 7))
        pygame.draw.line(surface, TEXT_PRIMARY, (cx, cy - 7), (cx, cy + 7), 2)


# ============================================================================
# KOMPONEN TOMBOL MINIMALIS
# ============================================================================
class MinimalButton:
    def __init__(
        self,
        rect,
        text,
        bg=SURFACE,
        hover_bg=SURFACE_SUBTLE,
        text_color=TEXT_PRIMARY,
        border_color=BORDER,
        font=None,
        radius=12,
    ):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.bg = bg
        self.hover_bg = hover_bg
        self.text_color = text_color
        self.border_color = border_color
        self.font = font
        self.radius = radius
        self.hovered = False

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event):
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )

    def draw(self, surface, default_font):
        font = self.font or default_font
        fill = self.hover_bg if self.hovered else self.bg
        pygame.draw.rect(surface, fill, self.rect, border_radius=self.radius)
        if self.border_color is not None:
            pygame.draw.rect(surface, self.border_color, self.rect, width=1, border_radius=self.radius)
        lbl = font.render(self.text, True, self.text_color)
        surface.blit(lbl, lbl.get_rect(center=self.rect.center))


# ============================================================================
# UTILITAS TEKS & PEMUAT GAMBAR TERTANAM
# ============================================================================
def normalize_text(text):
    decomposed = unicodedata.normalize("NFKD", text)
    ascii_only = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    cleaned = "".join(
        ch if (ch.isalnum() or ch.isspace()) else " " for ch in ascii_only.upper()
    )
    return " ".join(cleaned.split())


def load_embedded_image(key, max_w, max_h):
    b64_data = EMBEDDED_IMAGES.get(key, "")
    if not b64_data:
        return None, False
    try:
        raw_bytes = base64.b64decode(b64_data)
        img = pygame.image.load(io.BytesIO(raw_bytes)).convert_alpha()
        iw, ih = img.get_size()
        scale = min(max_w / iw, max_h / ih)
        nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
        img = pygame.transform.smoothscale(img, (nw, nh))
        return img, True
    except Exception:
        return None, False


# ============================================================================
# MESIN UTAMA GAME TEBAK BRAND (JUNGLE INTERACTIVE EDITION)
# ============================================================================
class TebakBrandJungle:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.sfx = SoundFX()

        self.font_title = pygame.font.SysFont("segoeui,helvetica,arial,dejavusans", 44, bold=True)
        self.font_h1 = pygame.font.SysFont("segoeui,helvetica,arial,dejavusans", 36, bold=True)
        self.font_h2 = pygame.font.SysFont("segoeui,helvetica,arial,dejavusans", 24, bold=True)
        self.font_h3 = pygame.font.SysFont("segoeui,helvetica,arial,dejavusans", 17, bold=True)
        self.font_body = pygame.font.SysFont("segoeui,helvetica,arial,dejavusans", 15)
        self.font_small = pygame.font.SysFont("segoeui,helvetica,arial,dejavusans", 13)
        self.font_timer = pygame.font.SysFont("consolas,segoeui,arial,dejavusans", 20, bold=True)
        self.font_input = pygame.font.SysFont("consolas,segoeui,arial,dejavusans", 21, bold=True)

        # Frame logo brand persegi tepat di tengah
        self.image_box = pygame.Rect((WIDTH - 356) // 2, 96, 356, 356)
        self.loaded_images = {}
        for lvl in LEVELS:
            surf, ok = load_embedded_image(
                lvl["key"], self.image_box.w - 24, self.image_box.h - 24
            )
            self.loaded_images[lvl["id"]] = (surf, ok)

        # Elemen atmosfer & interaksi bertema Jungle
        self.leaves = [FallingLeaf(initial_spread=True) for _ in range(22)]
        self.butterflies = [JungleButterfly() for _ in range(2)]
        self.monkey = InteractiveMonkey(anchor_x=108, anchor_y=70, vine_len=146)
        self.lion = InteractiveLion(cx=692, cy=352)
        self.bananas = []
        self.floating_texts = []

        self.active_levels = list(LEVELS)
        self._last_first_id = None
        self.state = "MENU"  # MENU, PLAYING, LEVEL_CLEAR, VICTORY, GAME_OVER
        self.reset_game()
        self._build_buttons()

        pygame.key.set_repeat(340, 40)

    def _build_buttons(self):
        self.btn_start = MinimalButton(
            (WIDTH // 2 - 125, 352, 250, 52),
            "Mulai Petualangan",
            bg=ACCENT,
            hover_bg=ACCENT_HOVER,
            text_color=WHITE,
            border_color=None,
            font=self.font_h3,
            radius=14,
        )

        self.btn_submit = MinimalButton(
            (516, 476, 114, 48),
            "Jawab",
            bg=ACCENT,
            hover_bg=ACCENT_HOVER,
            text_color=WHITE,
            border_color=None,
            font=self.font_h3,
            radius=12,
        )
        self.btn_back_menu = MinimalButton(
            (WIDTH // 2 - 64, 540, 128, 34),
            "Menu",
            bg=SURFACE,
            hover_bg=SURFACE_SUBTLE,
            text_color=TEXT_SECONDARY,
            border_color=BORDER,
            font=self.font_small,
            radius=17,
        )

        self.btn_next = MinimalButton(
            (WIDTH // 2 - 120, 384, 240, 48),
            "Lanjut ->",
            bg=ACCENT,
            hover_bg=ACCENT_HOVER,
            text_color=WHITE,
            border_color=None,
            font=self.font_h3,
            radius=12,
        )

        self.btn_restart = MinimalButton(
            (WIDTH // 2 - 186, 472, 176, 46),
            "Main Lagi",
            bg=ACCENT,
            hover_bg=ACCENT_HOVER,
            text_color=WHITE,
            border_color=None,
            font=self.font_h3,
            radius=12,
        )
        self.btn_end_menu = MinimalButton(
            (WIDTH // 2 + 10, 472, 176, 46),
            "Menu Utama",
            bg=SURFACE,
            hover_bg=SURFACE_SUBTLE,
            text_color=TEXT_PRIMARY,
            border_color=BORDER,
            font=self.font_h3,
            radius=12,
        )

    def reset_game(self):
        self.active_levels = list(LEVELS)
        if len(self.active_levels) > 1:
            for _ in range(6):
                random.shuffle(self.active_levels)
                if self.active_levels[0]["id"] != self._last_first_id:
                    break
        if self.active_levels:
            self._last_first_id = self.active_levels[0]["id"]
        self.level_idx = 0
        self.score = 0
        self.lives = MAX_LIVES
        self.streak = 0
        self.solved_count = 0
        self.user_input = ""
        self.feedback_msg = ""
        self.feedback_color = TEXT_SECONDARY
        self.feedback_timer = 0.0
        self.shake_timer = 0.0
        self.time_remaining = GAME_DURATION
        self.last_tick_second = int(GAME_DURATION)
        self.game_over_reason = ""
        self.last_earned_points = 0
        self.level_elapsed = 0.0
        self.particles = []
        self.bananas = []
        self.floating_texts = []
        self.ui_time = 0.0
        self.monkey.cooldown = 0.0
        self.monkey.set_mood("idle", 0.0)
        self.lion.reset_for_game()

    @property
    def current_level(self):
        return self.active_levels[self.level_idx]

    def spawn_confetti(self, cx, cy, count=36, palette=None):
        for _ in range(count):
            self.particles.append(Particle(cx, cy, palette=palette))

    def set_feedback(self, msg, color, duration=2.4):
        self.feedback_msg = msg
        self.feedback_color = color
        self.feedback_timer = duration

    def handle_jungle_click(self, pos):
        """Menangani klik interaktif pada Pisang Emas, Monyet, Singa, & Kupu-kupu."""
        is_playing = self.state == "PLAYING"

        for b in self.bananas:
            if b.alive and b.hit_test(pos):
                b.alive = False
                self.sfx.play("banana")
                self.spawn_confetti(b.x, b.y, count=18, palette=[GOLD, WARNING, SUCCESS, (255, 232, 110)])
                if is_playing:
                    self.score += 5
                    self.floating_texts.append(FloatingText(b.x, b.y - 10, "+5 pts Pisang!", WARNING, self.font_h3))
                else:
                    self.floating_texts.append(FloatingText(b.x, b.y - 10, "Nyam!", WARNING, self.font_h3))
                return True

        if self.monkey.hit_test(pos):
            self.sfx.play("monkey")
            threw_banana = self.monkey.interact(is_playing)
            self.spawn_confetti(self.monkey.pos[0], self.monkey.pos[1] - 10, count=12, palette=LEAF_PALETTE + [GOLD])
            if threw_banana or not is_playing:
                self.bananas.append(GoldenBanana(self.monkey.pos[0] + 18, self.monkey.pos[1] - 6))
            return True

        if self.lion.hit_test(pos):
            self.sfx.play("roar")
            gave_boost = self.lion.interact(is_playing)
            self.spawn_confetti(self.lion.cx, self.lion.cy - 18, count=16, palette=[GOLD, WARNING, ACCENT])
            if gave_boost:
                self.time_remaining = min(GAME_DURATION, self.time_remaining + 3.0)
                self.last_tick_second = math.ceil(self.time_remaining)
                self.floating_texts.append(
                    FloatingText(self.lion.cx, self.lion.cy - 54, "+3 dtk Semangat!", WARNING, self.font_h3)
                )
            return True

        for bf in self.butterflies:
            if bf.hit_test(pos):
                bf.flutter_away()
                self.sfx.play("flutter")
                self.spawn_confetti(bf.x, bf.y, count=10, palette=[bf.color, GOLD, WHITE])
                return True

        return False

    def check_answer(self):
        guess = normalize_text(self.user_input)
        if not guess:
            self.set_feedback("Ketik nama brand terlebih dahulu.", WARNING, 1.8)
            return

        lvl = self.current_level
        accepted = [normalize_text(a) for a in lvl["accepted"]]
        main_ans = normalize_text(lvl["answer"])
        if main_ans not in accepted:
            accepted.append(main_ans)

        if guess in accepted:
            speed_bonus = max(0, int(40 - self.level_elapsed * 3.0))
            streak_bonus = self.streak * 15
            earned = 100 + speed_bonus + streak_bonus
            self.score += earned
            self.last_earned_points = earned
            self.streak += 1
            self.solved_count += 1
            self.sfx.play("correct")
            self.spawn_confetti(WIDTH // 2, self.image_box.centery, count=42)
            self.monkey.swing_boost = 0.85
            self.monkey.set_mood("happy", 2.2, "Yeay, benar!")
            self.lion.set_mood("happy", 2.2, "Luar biasa!")
            self.state = "LEVEL_CLEAR"
        else:
            close = difflib.get_close_matches(guess, accepted, n=1, cutoff=0.75)
            self.lives -= 1
            self.streak = 0
            self.shake_timer = 0.28
            self.sfx.play("wrong")
            self.monkey.set_mood("surprised", 1.5, "Ups!")
            self.lion.set_mood("sad", 1.5, "Coba lagi!")

            if self.lives <= 0:
                self.game_over_reason = "Nyawa habis"
                self.state = "GAME_OVER"
            elif close:
                self.set_feedback("Hampir tepat — periksa kembali ejaannya.", WARNING, 2.5)
            else:
                self.set_feedback("Belum tepat. Coba lagi!", DANGER, 2.5)

    def advance_level(self):
        if self.level_idx + 1 < len(self.active_levels):
            self.level_idx += 1
            self.user_input = ""
            self.feedback_msg = ""
            self.feedback_timer = 0.0
            self.level_elapsed = 0.0
            self.state = "PLAYING"
        else:
            self.sfx.play("win")
            self.spawn_confetti(WIDTH // 2, 180, count=65)
            self.monkey.swing_boost = 1.0
            self.monkey.set_mood("happy", 4.0, "Juara Hutan!")
            self.lion.set_mood("happy", 4.0, "Raja Hutan bangga!")
            self.state = "VICTORY"

    # ------------------------------------------------------------------------
    # INPUT HANDLING
    # ------------------------------------------------------------------------
    def handle_events(self):
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.state != "LEVEL_CLEAR"
            ):
                if self.handle_jungle_click(event.pos):
                    continue

            if self.state == "MENU":
                if self.btn_start.is_clicked(event) or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN
                ):
                    self.sfx.play("click")
                    self.reset_game()
                    self.state = "PLAYING"

            elif self.state == "PLAYING":
                if self.btn_submit.is_clicked(event):
                    self.check_answer()
                elif self.btn_back_menu.is_clicked(event):
                    self.sfx.play("click")
                    self.state = "MENU"
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        self.check_answer()
                    elif event.key == pygame.K_BACKSPACE:
                        self.user_input = self.user_input[:-1]
                    elif event.key == pygame.K_ESCAPE:
                        self.sfx.play("click")
                        self.state = "MENU"
                    elif len(self.user_input) < 26 and (
                        event.unicode.isalnum() or event.unicode in (" ", "'", "-")
                    ):
                        self.user_input += event.unicode.upper()

            elif self.state == "LEVEL_CLEAR":
                if self.btn_next.is_clicked(event) or (
                    event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE)
                ):
                    self.sfx.play("click")
                    self.advance_level()

            elif self.state in ("VICTORY", "GAME_OVER"):
                if self.btn_restart.is_clicked(event) or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN
                ):
                    self.sfx.play("click")
                    self.reset_game()
                    self.state = "PLAYING"
                elif self.btn_end_menu.is_clicked(event) or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
                ):
                    self.sfx.play("click")
                    self.state = "MENU"

        for btn in (
            self.btn_start,
            self.btn_submit,
            self.btn_back_menu,
            self.btn_next,
            self.btn_restart,
            self.btn_end_menu,
        ):
            btn.update(mouse_pos)

    # ------------------------------------------------------------------------
    # UPDATE LOOP (ANIMASI JUNGLE, HEWAN INTERAKTIF & TIMER 45 DETIK)
    # ------------------------------------------------------------------------
    def update(self, dt):
        self.ui_time += dt
        mouse_pos = pygame.mouse.get_pos()

        for leaf in self.leaves:
            leaf.update(dt)

        for bf in self.butterflies:
            bf.update(dt)

        low_time = self.state == "PLAYING" and self.time_remaining <= 10.0
        self.monkey.update(dt, mouse_pos)
        self.lion.update(dt, mouse_pos, low_time=low_time)

        for b in self.bananas:
            b.update(dt)
        self.bananas = [b for b in self.bananas if b.alive]

        for ft in self.floating_texts:
            ft.update(dt)
        self.floating_texts = [ft for ft in self.floating_texts if ft.life > 0]

        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)

        if self.feedback_timer > 0:
            self.feedback_timer = max(0.0, self.feedback_timer - dt)
            if self.feedback_timer == 0:
                self.feedback_msg = ""

        if self.state == "PLAYING":
            self.time_remaining = max(0.0, self.time_remaining - dt)
            self.level_elapsed += dt

            sec_left = math.ceil(self.time_remaining)
            if 1 <= sec_left <= 5 and sec_left < self.last_tick_second:
                self.sfx.play("tick")
            self.last_tick_second = sec_left

            if self.time_remaining <= 0.0:
                self.time_remaining = 0.0
                self.game_over_reason = "Waktu 45 detik habis"
                self.sfx.play("timeup")
                self.lion.set_mood("sad", 3.0, "Waktu habis!")
                self.state = "GAME_OVER"

        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]

        over_interactive = (
            self.state != "LEVEL_CLEAR"
            and (
                self.monkey.hovered
                or self.lion.hovered
                or any(b.hit_test(mouse_pos) for b in self.bananas)
                or any(bf.hit_test(mouse_pos) for bf in self.butterflies)
            )
        )
        over_btn = (
            (self.state == "MENU" and self.btn_start.hovered)
            or (self.state == "PLAYING" and (self.btn_submit.hovered or self.btn_back_menu.hovered))
            or (self.state == "LEVEL_CLEAR" and self.btn_next.hovered)
            or (self.state in ("VICTORY", "GAME_OVER") and (self.btn_restart.hovered or self.btn_end_menu.hovered))
        )
        try:
            cursor = pygame.SYSTEM_CURSOR_HAND if (over_interactive or over_btn) else pygame.SYSTEM_CURSOR_ARROW
            pygame.mouse.set_cursor(cursor)
        except Exception:
            pass

    # ------------------------------------------------------------------------
    # RENDERING TEMA JUNGLE
    # ------------------------------------------------------------------------
    def draw_jungle_background(self):
        self.screen.fill(BG)

        # Siluet perbukitan/semak hutan lembut di tepi bawah
        bush_y = HEIGHT - 16
        for bx, br in ((42, 46), (118, 36), (190, 42), (618, 40), (696, 48), (768, 42)):
            pygame.draw.circle(self.screen, SURFACE_SUBTLE, (bx, bush_y), br)

        # Dedaunan berjatuhan
        for leaf in self.leaves:
            leaf.draw(self.screen)

        # Kanopi sulur lembut di sudut atas kiri & kanan (tidak menutupi HUD)
        sway = math.sin(self.ui_time * 1.4) * 5
        for sx, dx in ((14, 1), (WIDTH - 14, -1)):
            pts = [
                (int(sx), 0),
                (int(sx + dx * 18 + sway * 0.4), 24),
                (int(sx + dx * 10 + sway * 0.8), 52),
            ]
            pygame.draw.lines(self.screen, (118, 168, 102), False, pts, 3)
            pygame.draw.ellipse(self.screen, (148, 194, 126), (pts[1][0] - 8, pts[1][1] - 4, 16, 9))
            pygame.draw.ellipse(self.screen, (124, 176, 108), (pts[2][0] - 7, pts[2][1] - 4, 14, 8))

    def draw_jungle_companions(self):
        is_playing = self.state == "PLAYING"
        self.monkey.draw(self.screen, self.font_small)
        self.lion.draw(self.screen, self.font_small, is_playing=is_playing)
        for bf in self.butterflies:
            bf.draw(self.screen)
        for b in self.bananas:
            b.draw(self.screen)

    def draw_hearts(self, x, y, lives, max_lives=MAX_LIVES):
        for i in range(max_lives):
            cx = x + i * 24
            color = DANGER if i < lives else SURFACE_SUBTLE
            pygame.draw.circle(self.screen, color, (cx - 4, y - 2), 5)
            pygame.draw.circle(self.screen, color, (cx + 4, y - 2), 5)
            pygame.draw.polygon(self.screen, color, [(cx - 9, y), (cx + 9, y), (cx, y + 9)])

    def draw_timer_badge(self, cx, cy):
        sec_display = math.ceil(self.time_remaining)
        time_str = f"00:{sec_display:02d}"

        if self.time_remaining <= 5.0:
            bg, fg, border = DANGER_SOFT, DANGER, DANGER
        elif self.time_remaining <= 15.0:
            bg, fg, border = WARNING_SOFT, WARNING, WARNING
        else:
            bg, fg, border = SURFACE, TEXT_PRIMARY, BORDER

        pill = pygame.Rect(0, 0, 106, 34)
        pill.center = (cx, cy)
        pygame.draw.rect(self.screen, bg, pill, border_radius=17)
        pygame.draw.rect(self.screen, border, pill, width=1, border_radius=17)

        icon_x, icon_y = pill.x + 20, pill.centery
        pygame.draw.circle(self.screen, fg, (icon_x, icon_y), 7, width=2)
        pygame.draw.line(self.screen, fg, (icon_x, icon_y), (icon_x, icon_y - 4), 2)
        pygame.draw.line(self.screen, fg, (icon_x, icon_y), (icon_x + 3, icon_y), 2)

        txt = self.font_timer.render(time_str, True, fg)
        self.screen.blit(txt, txt.get_rect(midleft=(pill.x + 34, pill.centery + 1)))

    def draw_menu(self):
        self.draw_jungle_companions()

        tag = pygame.Rect(WIDTH // 2 - 144, 170, 288, 30)
        pygame.draw.rect(self.screen, SURFACE, tag, border_radius=15)
        pygame.draw.rect(self.screen, BORDER, tag, width=1, border_radius=15)
        tag_txt = self.font_small.render("8 BRAND  •  45 DETIK  •  JUNGLE", True, TEXT_SECONDARY)
        self.screen.blit(tag_txt, tag_txt.get_rect(center=tag.center))

        title = self.font_title.render("Tebak Brand", True, TEXT_PRIMARY)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 242)))

        sub = self.font_body.render(
            "Tebak 8 logo brand sebelum waktu 45 detik berakhir.", True, TEXT_SECONDARY
        )
        self.screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 288)))

        pygame.draw.line(self.screen, BORDER, (WIDTH // 2 - 56, 320), (WIDTH // 2 + 56, 320), 1)

        self.btn_start.draw(self.screen, self.font_h3)

        tip = self.font_small.render(
            "Interaktif: Klik Monyet (lempar pisang +5 pts) & Singa (auman +3 dtk)!",
            True,
            TEXT_PRIMARY,
        )
        self.screen.blit(tip, tip.get_rect(center=(WIDTH // 2, 434)))

        foot = self.font_small.render(
            "Enter: Mulai / Jawab   •   Esc: Menu", True, TEXT_SECONDARY
        )
        self.screen.blit(foot, foot.get_rect(center=(WIDTH // 2, HEIGHT - 38)))

    def draw_playing(self):
        shake_x = random.randint(-5, 5) if self.shake_timer > 0 else 0

        # 1. Garis progres timer tipis di tepi atas
        ratio = max(0.0, min(1.0, self.time_remaining / GAME_DURATION))
        bar_col = DANGER if self.time_remaining <= 5 else (WARNING if self.time_remaining <= 15 else ACCENT)
        pygame.draw.rect(self.screen, SURFACE_SUBTLE, (0, 0, WIDTH, 4))
        pygame.draw.rect(self.screen, bar_col, (0, 0, int(WIDTH * ratio), 4))

        # 2. Header HUD Minimalis
        lvl = self.current_level
        lvl_txt = self.font_h3.render(f"{self.level_idx + 1:02d} / {len(self.active_levels):02d}", True, TEXT_PRIMARY)
        self.screen.blit(lvl_txt, (36, 30))

        for idx in range(len(self.active_levels)):
            dx = 106 + idx * 12
            dy = 41
            if idx < self.level_idx:
                pygame.draw.circle(self.screen, SUCCESS, (dx, dy), 4)
            elif idx == self.level_idx:
                pygame.draw.circle(self.screen, ACCENT, (dx, dy), 5)
            else:
                pygame.draw.circle(self.screen, BORDER, (dx, dy), 3)

        self.draw_timer_badge(WIDTH // 2, 40)

        score_txt = self.font_h3.render(f"{self.score} pts", True, TEXT_PRIMARY)
        self.screen.blit(score_txt, score_txt.get_rect(midright=(WIDTH - 118, 40)))
        self.draw_hearts(WIDTH - 90, 39, self.lives)

        pygame.draw.line(self.screen, BORDER, (36, 70), (WIDTH - 36, 70), 1)

        # 3. Teman Hutan Interaktif di sisi kiri & kanan
        self.draw_jungle_companions()

        # 4. Bingkai Logo Brand Persegi Minimalis
        frame = self.image_box.move(shake_x, 0)
        pygame.draw.rect(self.screen, SURFACE, frame, border_radius=18)
        pygame.draw.rect(self.screen, BORDER, frame, width=2, border_radius=18)

        img_surf, ok = self.loaded_images[lvl["id"]]
        if ok and img_surf is not None:
            self.screen.blit(img_surf, img_surf.get_rect(center=frame.center))

        # 5. Kotak Input + Tombol Jawab Sejajar
        input_rect = pygame.Rect(170 + shake_x, 476, 336, 48)
        pygame.draw.rect(self.screen, SURFACE, input_rect, border_radius=12)
        border_col = DANGER if self.shake_timer > 0 else BORDER_FOCUS
        pygame.draw.rect(
            self.screen, border_col, input_rect, width=2 if self.shake_timer > 0 else 1, border_radius=12
        )

        cursor = "|" if int(self.ui_time * 2.4) % 2 == 0 else ""
        if self.user_input:
            inp_surf = self.font_input.render(self.user_input + cursor, True, TEXT_PRIMARY)
            self.screen.blit(inp_surf, inp_surf.get_rect(midleft=(input_rect.x + 16, input_rect.centery)))
        else:
            ph = self.font_body.render("Ketik nama brand..." + cursor, True, TEXT_LIGHT)
            self.screen.blit(ph, ph.get_rect(midleft=(input_rect.x + 16, input_rect.centery)))

        self.btn_submit.draw(self.screen, self.font_h3)

        # 6. Tombol Menu Minimalis
        self.btn_back_menu.draw(self.screen, self.font_small)

        # 7. Feedback singkat di bawah
        if self.feedback_msg:
            fb = self.font_small.render(self.feedback_msg, True, self.feedback_color)
            self.screen.blit(fb, fb.get_rect(center=(WIDTH // 2, 598)))

    def draw_level_clear(self):
        self.draw_playing()
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((*BG, 215))
        self.screen.blit(overlay, (0, 0))

        modal = pygame.Rect(WIDTH // 2 - 210, 198, 420, 266)
        pygame.draw.rect(self.screen, SURFACE, modal, border_radius=18)
        pygame.draw.rect(self.screen, BORDER, modal, width=1, border_radius=18)

        pill = pygame.Rect(WIDTH // 2 - 64, 226, 128, 30)
        pygame.draw.rect(self.screen, SUCCESS_SOFT, pill, border_radius=15)
        st = self.font_small.render("JAWABAN BENAR", True, SUCCESS)
        self.screen.blit(st, st.get_rect(center=pill.center))

        lvl = self.current_level
        ans = self.font_h2.render(lvl["answer"], True, TEXT_PRIMARY)
        self.screen.blit(ans, ans.get_rect(center=(WIDTH // 2, 294)))

        pts = self.font_body.render(
            f"+{self.last_earned_points} poin   •   Sisa waktu {math.ceil(self.time_remaining)} detik",
            True,
            TEXT_SECONDARY,
        )
        self.screen.blit(pts, pts.get_rect(center=(WIDTH // 2, 336)))

        self.btn_next.text = "Lihat Hasil ->" if self.level_idx + 1 == len(self.active_levels) else "Level Berikutnya ->"
        self.btn_next.draw(self.screen, self.font_h3)

    def draw_end_screen(self, badge_text, badge_bg, accent, subtitle_text, time_label):
        self.draw_jungle_companions()

        card = pygame.Rect(WIDTH // 2 - 215, 134, 430, 312)
        pygame.draw.rect(self.screen, SURFACE, card, border_radius=20)
        pygame.draw.rect(self.screen, BORDER, card, width=1, border_radius=20)

        pill = pygame.Rect(WIDTH // 2 - 74, 166, 148, 30)
        pygame.draw.rect(self.screen, badge_bg, pill, border_radius=15)
        st = self.font_small.render(badge_text, True, accent)
        self.screen.blit(st, st.get_rect(center=pill.center))

        score_big = self.font_h1.render(f"{self.score} pts", True, TEXT_PRIMARY)
        self.screen.blit(score_big, score_big.get_rect(center=(WIDTH // 2, 236)))

        sub = self.font_body.render(subtitle_text, True, TEXT_SECONDARY)
        self.screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 276)))

        pygame.draw.line(self.screen, BORDER, (card.x + 48, 312), (card.right - 48, 312), 1)

        stat_1 = self.font_body.render(
            f"Terjawab  •  {self.solved_count} dari {len(self.active_levels)} brand", True, TEXT_PRIMARY
        )
        self.screen.blit(stat_1, stat_1.get_rect(center=(WIDTH // 2, 350)))

        stat_2 = self.font_body.render(time_label, True, TEXT_SECONDARY)
        self.screen.blit(stat_2, stat_2.get_rect(center=(WIDTH // 2, 384)))

        self.btn_restart.draw(self.screen, self.font_h3)
        self.btn_end_menu.draw(self.screen, self.font_h3)

    def draw(self):
        self.draw_jungle_background()

        if self.state == "MENU":
            self.draw_menu()
        elif self.state == "PLAYING":
            self.draw_playing()
        elif self.state == "LEVEL_CLEAR":
            self.draw_level_clear()
        elif self.state == "VICTORY":
            used = max(0, int(round(GAME_DURATION - self.time_remaining)))
            self.draw_end_screen(
                badge_text="SELESAI!",
                badge_bg=SUCCESS_SOFT,
                accent=SUCCESS,
                subtitle_text="Semua brand berhasil ditebak",
                time_label=f"Waktu bermain  •  {used} dari {int(GAME_DURATION)} detik",
            )
        elif self.state == "GAME_OVER":
            badge = "WAKTU HABIS" if "Waktu" in self.game_over_reason else "GAME OVER"
            self.draw_end_screen(
                badge_text=badge,
                badge_bg=DANGER_SOFT,
                accent=DANGER,
                subtitle_text=self.game_over_reason,
                time_label=f"Sisa nyawa  •  {max(0, self.lives)} dari {MAX_LIVES}",
            )

        for p in self.particles:
            p.draw(self.screen)

        for ft in self.floating_texts:
            ft.draw(self.screen)

        pygame.display.flip()

    def run(self):
        while True:
            dt = min(0.1, self.clock.tick(FPS) / 1000.0)
            self.handle_events()
            self.update(dt)
            self.draw()


# ============================================================================
# DATA 8 LOGO BRAND TERTANAM (brand_1 HINGGA brand_8)
# ============================================================================
EMBEDDED_IMAGES = {
    "brand_1": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAQDAwQDAwQEBAQFBQQFBwsHBwYGBw4KCggLEA4RERAOEA8SFBoWEhMYEw8QFh8XGBsb"
        "HR0dERYgIh8cIhocHRz/2wBDAQUFBQcGBw0HBw0cEhASHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwc"
        "HBwcHBwcHBz/wAARCAIcAhwDASIAAhEBAxEB/8QAHQABAAICAwEBAAAAAAAAAAAAAAcIBQYBBAkDAv/EAEUQAAEDAwIDBQMJBgQF"
        "BQEAAAABAgMEBQYHERIhMQgiQVFhE3GBFBUjMkJikaGxJDNDUsHRFiVy4TRTgpLCF0RForLw/8QAFAEBAAAAAAAAAAAAAAAAAAAA"
        "AP/EABQRAQAAAAAAAAAAAAAAAAAAAAD/2gAMAwEAAhEDEQA/AL/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAA3QADr1ddT0ESy1M8UMadXyvRqJ8VI6yLX7AMZc6Oqv9PNOi7expd5HflyAk0FfqjtOLcXuZjWEX66e"
        "DXuhWNq/FUPm3UPWy9N4rdp9SUDHdHVs+6p+CgWE3TzOd08yu6U3aFubuJanHre1fsoqqqfkcriOvki7rmVoYn3Y/wDYCw26eZzu"
        "hXlMT18h5tzCzyr5Oj2/8Rw9oS195Vx24t8uJUX+gFhtwV6dqdrHZNnXXTiKsiTm51DPt+qn3pe1DRUUiRZHiV+tDvtOWnWRifHk"
        "BPwI9xzW7BMo4W0GRUaSu5eymd7NyL8TfYKiKpjSSKRkka9HMciovxQD6gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAcKuwHJ+Vdt7iPNQ9Z8Z08jSKtqVqbo/lFQUvflevgmydPiRo2g1U1oRH10zsOxeVeUEf/FSt9fL"
        "8gJHzjXHDsG4oKy5NqbgvJtHR/SyuXy2ToR63P8AVnUhVbiuNR4/a37bV1z5SbeaNN/w7RrC9PYvlMFFFNWNTeSvrnccir4ru7od"
        "HLdf8SxlHwU063KqbySOlTdqL/q6AaxS9nGqv8zanOcxul5lVd3QQyLFEi+Xr+BINl0nwLCoWOpbJboOD+NUIjlVfNVcV6yTtJZT"
        "dnOZbGQWyBenAnG/8VIvu2TXm+yuluNzq6l7l3XjkXb8ALsXDVLB8cY6N95oo+H+HTJxfk1DUq/tN4fSqqU0VdVr5xx7J+alPuFP"
        "JDkCz1T2rKFqqlPj9S7/AFyIh0Hdq6bdeHG27es/+xXAAWRZ2rn7px42m3pP/sZGl7VVsc79psFWxPNj2uKugC41u7S2F1itbUOr"
        "KRVXn7WLdE/A26h1CwnJ0SKO7W2o4uXBPsm/wcULOFRN90TZfNALxX7RTT/L4llqLHRq93Ns9J3HJ6oreRoc/Z9yDFpXVGBZxcKB"
        "W820la5ZYl9N/D8Cu1mzK/49I19su9XT8PRqSKrfwUlbGu01kFuVsd6pIbjCnV7Po5E/ooG3N1Z1I08kSPOsQdcKBi7Lc7V3k281"
        "an+xKOFau4lnsTVtF1hWpX61LMvBK1fLhX+hisV1rxDMUbTrVtpKmRNlp6xOHf036KdTMtBMRzJ619PC61XX6zK63O9m7fzXbkoE"
        "sgrct31S0WVEukDswxaPb9phT9phb6p47EuYFqnjWotEk9mr2OnRPpKWReGaNfJWrzA3UAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAADV85zyy6f2WS63mqbFE1NmR79+V3g1qeKgZ25XSks9HNWV1RHT0sLeJ8sjka1qee5X67apZX"
        "qzcZrFpnTOprWx3BU3+duzGp4+z8zp23Fsp7QddFd8sWe0YTG9H0tpYqtfUonRz/AEJgvF+xfSXHY43pBQ0kLdoKSFqcT/RE8feB"
        "gdP9EcewJzrpVqt0vz045rlXLxO38VTf6pjM97QtjxlZKSzo26XBvdVWL9FGvq7x+BBmoutd8zmSSmhe+gtG/Knids5/q5fH3EYg"
        "bdl+pmSZtM5bncHpT792mhXhjb8E6mooiJ0TYAAAAAAAAAAAAAAAAAB478906bG+4ZrBlGFOZHTVrqmhRd1paheJu3ovVDQgBdPA"
        "tc8czRrKSqc23XJybLT1CpwvX7q9FOhnmglsyCr+fcaqXY/k0ffZV0ndZI7r3kQp41ytcioqoqdFTwJh0418u+KOhobw59xtKLtu"
        "5d5Yk9F8U9FAkfGNabzht4hxjVGj+RVTl4Ke8MT6Co8t16IpPlPUxVcMc0EjZIZG8TXsXdHJ5opqdZQYvq3iqMnjp7la6pm6LyVW"
        "Lt4eKOQhZUyzs4V31qi/adyP577umoEVf0As0DD41k9ry60091s9XHVUU7d2vYvT0VPBTMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAANXzzOLXgGO1V5uk3BDEmzI/tSv8GoniqgdTUjUi06bWGS5XGTimd3KembzfO9ejUQirBNNbxqPfIc"
        "71Faqrvx26zO/d07PsucnmNNsFumpGQN1GzuFea72m1yJ3KePweqeZsesuskGEUr7VanMlvkzdvNKdPNfX0AyOqWr9t07olo6RI6"
        "m8vbtFTsVOGLyV23RPQp/kWS3TK7nJcbrVPqKl6+K91ieTU8EOjXVtRcquarrJnzVMzlc+R67q5TrgAAAAAAAAAAAAAAAAAAAAAA"
        "AABvtzVdtgZXGbLJkWQW21xNVz6qdrF28E35/kBb/s944th08pJpGq2a4OWpdv5L0JPq6SGtp5IJ4mSwyIrXsem6ORfBUPnbKGO2"
        "0FNSRNRsUEbY2onTZE2O2BWnJMQvmgl8myrDI5azEqh/FcrMiqvsk35vYhOuGZnac6sVNd7PUNmpZk5oi95jvFrk8FQz00TJo3Ry"
        "Ma9j02c1yboqFbMrx66aA5Q/L8Xiknw+uk/zW2M5pBv/ABGJ4IBZYGKxzIbflNmpLrbKhs9HUsR7HtXf4L6mVAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwq7IB1bncqW0UFTXVszYaWnYskkj12RqIVxxe3VnaCzhcqvET2YPZ5VbbKN6KiVT0X9"
        "4qeKHe1Vu9ZqvnFNplY53NtsCpNe6qPo1qc/Z7+ZKl8u9l0mwlFjjZDRUMSRU1O3kr3bckT1XxAwer2qNJp5ZUpaLgdeKhnDTwp0"
        "jb04lTyTwKYV1dUXKsnrKuZ81TO5XySPXdXKp3slyOuyu91V2uMivqKh2+2/JjfBqeiGJAAAAAAAAAAAAAAAAAAAAAAAAAAAATv2"
        "ZMV+ccirL7NHvDb2eziVfGR39kII2V2yNRVcvJETxUvZo9iKYhg1upXs4aqdqVE+/Xidz2/DYDfgAAOvW0UFfSzU1TC2WCZqsex6"
        "bo5F6odgAVlo5Krs454yhmdJJp7fpvoZHc0oZl8PcWWgmZPEyRjkex6I5rkXdFRfEwOcYdbs6xqustyia+CpYqI5U5xu8HJ6opE+"
        "huW3Gx3Sv00yiVfni0c6KZ6/8TT+G2/VUQCegOoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAR5rLqEzTvDaquj79z"
        "qP2eihTq+V3JNvcSE5dkUrfSous+uMtU/wClxbDncEadWS1HivwX9AN50Q0/XBcSWuuio/ILt+2XCof14l58O/khXzWzUV+c5M+n"
        "ppP8otzljhRF5SO8Xk6doPPf8L4wlqo5eG43RFbu3qyP7S/0KeAAAAAAAAAAAAAAAAAAAAAAAAAAAAAOFXYCRdFsNXMM4o45Y1dR"
        "US/KJ18Nk6J8VLyMbwpttsidEIk7P2ErjGHR19THw1902mfunNrPsp+HP4kugAAAAAGHvmQU1gSjfWKrIKmdtP7TwY53Tf08CJtf"
        "8Lq5aOiznHmq3Isdck+7Os0KfWavnyN61esq33TnIaVm/tkpnTRqnVr2d5FT15GuaD6iR6mafU7qtWvuVI35LWxu57qibbqnqgG4"
        "6fZnSZ7iltvlG7uVMaK9nix/2mr7lNpK44FI/SLWG54VM5zcfv6rWWxXL3WSfaYhY1q8gOQAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAADhV2TcCOtbs3/AMCaf3SviX9unb8mpWp1WR/JDraK4YzT/Tiiiq1RK2di1tbK7qr3JxLv7k/Q0XUNV1G10xnEWrx2"
        "yxN+ca1qLyV/2UX8jcte8sXF8CqIKd/BWXFfk8e3JURfrKnwAq5qdmEubZjcLir96Zr1ip2+CRt5J+PU08AAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAABv2kGEPzfMaWnkZvQUqpPUu25cKdG/FTQmtV7ka1FVyrsiJ4qXb0RwBMKxKJ1Qza516JNOqpzbv0b8AJKhibDE2NjU"
        "axqIjURNkREPoAAAAAAAda4U6VdBVU7kRUmjcxUX1TYoNoRnD9ONX6m2VL1ZbLjUvo5m791ruNUY78eXxPQFeh5aajMdQaiZD7JV"
        "a+Kve5qpy2Xi3AvF2jMUmu2Hw5Ja0VLzjcqVsD2dVYnNyfhzJE0/yunzbELTfKdU2q4Wue3+V+3eT4Ka5pFlkOpOmNtq6jhlklgW"
        "lqmu57vROF25omgNRJiGV5jp1UuXa3VK1VEjvGF678v1AsIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAfGrnZS0s08ioj"
        "ImK9yr5Im59iNdeshdjWleRVUbuGeSD5PEvjxv5IBo3Z0p35DdMyzypar5btXOhp3L1SFi8tv0+BoPaUyR11zSO1Mf8AQWyJEVvh"
        "xu5r+WxPukVjbhulNip3tRroaNKiXw7zk41KX5Tdn37JLrcnrutTUPci/d35fkBiQAAAAAAAAAAAAAAAAAAAAAAAAAAAMrjePVmU"
        "3uktNAxX1FS/hTZOTU8XL6IgEndn/Tv/ABVkSXithV1rtrkcnEndkl8E9dupcZrUamyJshgMNxWjw7HqK00TERkDU4neL3eLlNgA"
        "AAAAAAAA4d0PLXVGVJdRsmenRa6T9T1HqJWwQSSuXZrGq5V9x5R5XWfOGT3mq339tVyu3/6lAsz2McuWOsvWMTSd2VqVUDV805OR"
        "P1N/1TRcH1twnL492Utz3ttW5OSKq9FX4FU9Dcldi2qOPVnHwQyTpTy8+XC/ulzu0vY1u2ltbWwtX5RaJWVsbm9URq7r+QEyMdxI"
        "fo1zAr43JcOsl1a7iWrpY3uX73Dz/M2MAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAALyK+9p+ZbjT4djLHLx3e6xo5qL1a1U"
        "UsEV71K2vHaI06tqpxMoo5KtzfVFAkrUy4sxvTW8yxrweypfZRoi7c1TZChyIqIiL1TqXD7S1wWk08+Tp/7qpYz4IU9AAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAiKqoiIqqvJETqpcHQPTBcTs/zzcYkS717EVEcnOGPqjfeviRloBpU6/3BmSXWH/LKV37PG9P30iePqiFt"
        "WtRqbIiInoByAAAAAAAAAANX1HvDLDgmQ3B7kakFHIqKvmrdk/NTyxe9ZXukd9Z6q5fevMvp2uspSy6bfNbH7T3edsXCi81YnNf0"
        "QoSvMD7UtQ+lqoJ2Ls+J7XovkqLuenr0jzbTByu70d0tm/v3YeXh6QdnW4reNHMeV7uJY4XU6+nCuwGM7LlzfWaWUtHMv01sqJaV"
        "3Pps5VT9SayvvZx/y3INR7Gq8qW7PlankjlX+xYIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFe2OS49rByLu5KC0qiL5K5"
        "pYNehXTE1WXtWZYrv4dvYifgB9e1ZUcNlsNOip36h71T3IVcUsn2rnrx463w+kX8kK2AAAAAAAAAAAAAAAAAAAAAAAAACQdJ9NKn"
        "UO+ox7Xx2imVHVM23X7qeqmGwTB7hnt9httCxzY1XeefbuxM8V9/khePEcVoMNstNardEjIYW83Knee7xcvqBlLbbaa00NPRUcLY"
        "qaBqMYxqckRDtgAAAAAAAAADhV/E5NK1Uzin0/wm6XqZ6JLFGrIG783yqmzUT9fgBTTtXZsmT6irbIJOKjssfsU2XdFkXm5f0/Ag"
        "c7NfXT3OuqKyper6iokdJI5V6uVd1OsAL89kStWo0obCvSnq5Wp8V3KDF5uxo/i07ujfFlcv/wCQO7pcvzf2gtSqJPqzshmRPh/u"
        "WFK/Yi1I+1BmjU6OoIXL/wBqFgQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAvQrpirfY9qzKkcv723Rqn4FiyvcjEtnavhe"
        "v/yNpdt72psBjO1bGu+PSeG8ifkhWwtL2qqb2lhsdSm+8dS5q+5UKtKAAAAAAAAAAAAAAAAAAAAAADP4jiFzzW9Q2u2Qq6R6oski"
        "p3Ym+LlGIYfdM1vEVstcKvkcv0kip3Ym+LlUu1p5p5bNPrMyiomI+oenFPUqneld/b0A+mn+A27ALHHb6JiOlXvTVCp3pX+K+70N"
        "tCJsgAAAAAAAAAAAD8vejGq5VRETmqqUD7T2q6ZzlXzLbpldZrQ5W7ovKabxX3J0QnHtN62MxC0y4vZqhq3yuYqTPYvOmiX/AMlK"
        "KuVXKqruq+oHAAAdC8/Y0jRmndzd/NXu/wDyUYTqX87I9CtLpNFMqc6iqld+C7AfHEH+17UGaqnSOhiav/ahYIr3pQi3HXrU2v6t"
        "h9jAip5py2/IsIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACveqipZtftNrqvdZVcdG53T6ylhCAO1JTvo7JjORxN+ks11i"
        "kVydUa5UQDO9pC3JXacTTpvxUk7JOSeHiU3L6Z5QsynTe6xxIj0qqJZI/wDt3RShSckTfr4gcgAAAAAAAAAAAAAAAAAAbVgmA3bP"
        "rs2jt0SpA1fpqlydyJPf5+hnNMtIrrqFVMmc19LZmL9LVOTbi9Gea+pcjF8UtmI2mG22umbDTxpzVE7z1/mVfFQMfgeA2rArPHQW"
        "+JPaKm807k78rvNVNsOETZNjkAAAAAAAAAAN08wBDeumuFBphaH0lK9k+RVLVSCBF/dffd5IYPW3tIWzBIJrRYpIq7IXIrVVq8Ud"
        "N6uXxX0KLXm812QXOouVzqZKmuqHcUksi7qq/wBgPzd7tWX25VNxuE76isqXq+SR67q5VOkAAAAA9J9ALd8yaPY416cKuplnXf73"
        "ePOG30b7hX0tJEnFJUStja1PFVVEPTe7yswfS+pcio2O12xWp5cmbARt2bGuuVz1Cvy7q2tvEjGr5tavL9SwJDXZiszrZpRbqiVN"
        "p7jJJVPVfHicu35EygAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAj/WvG1ynTLI6BjeKZaZ0sSbc+NvNCQD5zxNnhkiem7Ht"
        "Vrk80XkoEbaG39uW6T2KZ7uJ7Kf5LMi9UVvdXf4FQM3srsey6821zVT2FS/h/wBKrun5KhYfQKZ2KZlnGBVC8CUtWtZSNX/lP8E+"
        "BqHacxlbdlFHeombQ3CLgkX77fH8AIJAAAAAAAAAAAAAADOYviF4zG4NorRRvnkX6z9tmMTzcvgBhGMdI9rGNVz3LsjUTdVX0Qn3"
        "Svs+VF2WG65TG6Ci3RzKLfZ8qfe8k9CTtMtC7VhbYq64NZX3nbfjenciX7qf1JdRNk2A69DQU9tpYqWkhZDTxNRrI427Nanoh2QA"
        "AAAAAAAABwq7GAybN7Bh9I6qvd0pqKJPCR6cS+5OpWfUXtjRMSakwygV7/q/LqtuyJ6tZ/cCzeUZjZMNtz6+93CGjpmp1kdzd6In"
        "VVKcau9qq5ZK2otOJe0t9rdux9WvKaVPT+VPzIHyfMb5mVe+uvlxnrJ3Lv8ASO7rfRreiGDA/UkjpXue9yue5d3Ocu6qvmp+QAAA"
        "AAACT+z5jTso1WsNPwcUNLJ8ql9EZzTf4lu+07eH0WnDrVTqvyq9VMdHG1Oqoq978iNOxhiCxwXvKJo9vaKlJA5U8E5uVPjyNxzx"
        "f8e9oLFccaiPocfjWvqk35cfVqL8AJtw+zMx7F7Ta2NRqUlNHEqJ5o1N/wAzNnCJscgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAKABXbV1r9PdW8RzyNFbQVjvm64K3ps7oq//AN4G/a0Yq3McArEp0SSqpUSqp3N577c1/FDKatYUzPsEu9nVE+UPjWSnd4sl"
        "bzaqGt6A5m7L8AgpLgu92tCrQVsbuvEzkir70Apiu+/NNl8U8jgkDWHC34XmtZAxipQ1arUUy7cuFV5p8FI/AAAAAAAByiKqoiIq"
        "qvRE6qBwfuKKSeRscTHySuXZrGJuqr6ISVg2h2S5i6OeaBbbbXLus9QmznJ91pZ7BtIscwaNklJTJUV23eqp04n7+nkBA+nfZ1uV"
        "9WKuyNX0FAvebTp+9kT1/lQs9juL2vFqBlFaqOOmgb/KnN3qq+JmETY5AAAADjiQxlzyS0WWNz7jcqSla1N19tM1q/gqgZQEP5F2"
        "mdObBunzz8tlT+HRsV6r8eSES5H21ItnssGPPcv2ZayTb/6p/cC3Ku2MTeMps2PwululzpaNjeqzSo1U+HU8/Ml7S2oeRo9iXZKC"
        "B/8ADo2cO3xXmRbcbtX3eZZrhW1FVKv2ppFev5gXvy/tZ4PYOOK2PqLxUt5IlO3hj3/1L/YgDM+1lmmRJJBakgs1K7lvCnFKqerl"
        "/oQGAO9dLzcL3UuqblW1FXO7mr55Fev5nRAAAAAAAAAAH2paWWtqYaaBivmmekbGp1c5V2RD4k89lfTpcuztLzVRcVtsu0qqqcnS"
        "/ZT4dfgBcDT+wUel2mVDSTq2NlvpVnqXr4u24nKpH/ZzoZsgqso1BrY1SovtW5lPxJzSFq8tjtdo/I6mS0WzCLQ5VvGTztg2b1bD"
        "v3lX08CWsQx2mxPGrZZaRqJBRQtiTl12TmoGbAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHDuhXC+oujGtlPem/R4vl"
        "ypDVIidyKo8Hem6/qpZA0zVDBKbUTD6+yzojZZG8dPL4xypzaqfEDXdcMDbmuIPnpGI+5W9FmgVvV7fFu/qhStUVqqioqKnJUXwL"
        "h6CZ3U3yz1WLX5VZk2Pu+TVDJOsjE5Nf+BEGv2my4pfXXqgh4bTcHbuRvSKXxT3KBDQOFXbqbRjuneTZU9qWy0VEka/xXt4I0/6l"
        "A1g/cMMtTK2KGJ8srl2RjGq5V+CFi8U7Lk0nBNkdzRidVp6XmvuVy/0JvxfTnGsPja212uGOToszk4pF97lAq1h3Z+yjJuCatjS1"
        "0Kr9edO+qejf7liMK0RxfDeCZlKlbXJzWoqU4lRfROiEhz1VPSRuknljijam6ukcjURPiR9keu+A4ujkrMipXyN/hUy+1d7tkAkZ"
        "rGtaiIiIidERDlVRCrmR9tCyUvEyx2WrrHJuiSVDkjYvw6kS5F2ts8vCOZQrR2yJ3/KZxORPeoF+3ysiarnuRrU5qrl2Q1G/aq4b"
        "jTVW5ZHb4XJ9hJUe78E3U84b5qRlmSPc66ZBcKhHfZWZUb+CGrvcr3cT1VzvNy7qBfHIO1/hFs9oy2x11zlb0WOPgYvxdsRZkHbQ"
        "v9Wrm2WyUtG1ej53LI5Ph0KwACS7/r9qFkXG2oyKeGJ/WOmRI27Ef1t0rblI6SsrKioe7qssiu/U6gAAAAAAAAAAAAAAAAAAADsU"
        "VHPcKyCkpY3SVE70jjY1ObnKuyIekuk2DUelGntPRzOZHM2NaqumXl39t3b+iFe+ydpEtfWLm93p1+T06qygZIn1n+MnuTohKOvO"
        "TVuQXC2aY47I750vSotbJH/Ap9+9v5bpuB0tI6abVDUe96k1sa/NtK5aG0td04U5K9CxSJsYXEsZosQx232WgjRlNRxJG3bxVOq/"
        "FTNgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAOFTdDkAV+1qxa44dkFFqjjMSuraHZlzpmJ/xMHiqp4qhJtJU2DV7B"
        "4pmq2ptdyiRVRF70bvFPRyKbfUU8dVBJDMxskUjVa5rk3RyL4FanNquzdnLpF45NO79Nuu26pQTL+iASzj2jeHYxs+C0xTTNT99U"
        "/SOT8ehlcgz7FMOg/wA0vNBRNYnKNZERfcjUOpqDjs+oWF1FJZ7zPQzzxpJT1VLIrUVdt0RVTq1TzZy2x3jHb/WW2+smS5QPVr1m"
        "VVV3k5FXqigXNyjth4lavaR2Wjq7pMnJH7ezZv8AHwIXyftc5teVkjtjKW1Qu5J7NvG/b3qQBucAbDf86yTJ3q+73uuq1X7Mkq8P"
        "4GvfqAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkrRfSms1SymOkaxzLVSqj6yo25Nb/KnqpruA4HddQ8iprNaoVdJIu8kqp3YWeLlU9E"
        "MSxfHtF8HdAySOno6OP2tVVP5LI7bm5f6IBxm2VWXRzA/btiZHFSxpT0VJGnOWTbZrUTx9TVdCcCr6KOtzXJkWTJ7+vtXcfNYIl5"
        "tYnl4GrYZaq7XnN25tfIHx4lanq20UUicpnIv7xULJMajWoiJtsB+kTYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAw+UY3b8tslXaLpTtnoqpite1yb7eqeqGYAFasSyS6aB5LFhmUzST4jWSKlqur+fsd+kb18jeNaNGLVq3ZGTwOjhvcLOKlrGd"
        "Hp1Rrl8Wqb5meGWnObFU2e8UzZ6WZOu3eY7wc1fBUIKx/K77oFeocYzCSWuxCd/DbrvsqrAi9GP9AKaZNjF0xC81Npu9K+nrad2z"
        "muTkqeaL4oYg9KtSdLMb1jx9jpVj+UqzjpLjBsrm+XPxb6FCNRdML/pndn0V4plSFy/Q1TE3jlTzRfP0A0wAAAAAAAAAAAAAAAAA"
        "AAAAAAAAADZ8FwK9ah36G02amWSV6/SSqnchb4ucpsOlOjN/1TuSNo43U1qjX6eukb3Wp5N81L34tieKaL4lI2D2VHRwM46msmVE"
        "fKqdVcvj7gOtpxpxYNGsTkjY+JsjWe1ra+XZFeqJz3XwRPBCLJ57n2lspSmp1mpNN7XNvK/6q3CRF6J90TVN+7St5+T0vyi1acUc"
        "n0si7tkuCovRPQsXYrFQY5a6W222mZT0dMxGRxsTZET+4H3ttuprVQ09HRwsgpadiMjjYmyNRPA7YAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAADFZBjdsym1VFru1LHVUU6bPjkTf4p5L6mVAFZZKTLezlWuloW1N/wBPJH7ug5umoEXxT0Ql"
        "6jrcO1oxTl8mulrnb3o3fXiXyVOrVN5liZPG6ORrXxvTZzXJuip6oQNl2h1xsN2kyjTK4fNN3345re5f2aq9NuiKoEHat9li74q6"
        "e6Yv7S52hN3LTIm88Kf+SFd5YZIJHRysdHI1dnNemyovqh6DYXr/AEtRXpj+cUEmOZGxeBW1CbQTL03a71MpqJoLh+psDqt0DaO5"
        "PTdldR7JxL6onJwHnECY9Q+zbmWCvkngpfna2NVVSopGqrkT7zeqEPSRvie6N7XNe1dla5NlT4AfkAAAAAAAAAAAAAAAAH1p6aar"
        "lbDTxSTTOXZGRtVyr8EJx087LWW5c6Kqu7fmS2O2VXTpvM5PRnh8QIQo6OouFTHTUsEk9RIvCyONquc5fchaDSLsnVVwdT3fNuKn"
        "peT2W5i99/lxr4J6FhMG0jw3SmgWekp4UqGN3luFYqK9fXdeie41DKdeaq/XJ+O6ZW516uy7sfXKm1NT+vF47Ab1lOaYlo1jkbJv"
        "Y0kMbeCmoKZqe0lXwRrU/Uiy04dlOvNygvuaNltWIRu46SysVUdMiLydIbTgGhDaO5tybN651/yd68e83OGnXyY1fImpjEYiImyI"
        "nggHWtttpLTRw0lFBHT0sLUayKNuzWodsAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAANXzPT3H"
        "s8oHUl8t0VS3ZUbJttIz1Ryc0IXkwTUrR+R1RhlyXIsfZzW01zt5WN8mr/YsgAIWxHtG41eahttyGGfHLzvwuprg3hY533XdFM9l"
        "mjuCajQLPV22lfLIm7ayjVGu9+7evxNkyzT3HM3pXU99tVNVoqbJI5mz2+5ycyIajQLIsOmdU6d5jV0LUXdKCtcskK+ieSAR3l3Y"
        "xrInSTYxfI5mc1SnrW8LvdxJyIQyTRLO8Vc75fjtW6Jv8anT2jPxT+xbBNWNTsG2jzDB3XCmbyWutTuLdPPh5my2HtLYBeHpT1df"
        "Naqp3WG4QujVF8gPO+oppqV6snhkicnVJGK1fzPknM9QpKfA8zi3VliuTZPH6Nzl/qa5dOzlpxd+JzsdihcvPige5oHnAC+1V2QM"
        "AnVVhfcYN/BsyKn5oYuTsYYi5V4LvdG+ScTeX5AUdBeOLsYYg1UWS73R6eKcTU/oZej7Ien9MqLN84VG388236IBQVVRE3VUQ7FJ"
        "QVVe9GUtNPO5eiRRq5V/A9G7X2e9OLKiPjxynerefHO5XfquxnlrcDwmDdZrHbWM/lWNrk+CcwKE4zoHn+Uqx1LYJ4IHfxqv6Jqf"
        "iTlh/YxY10c2UXzi8XU9E3bn5cSkoXvtPYPQSOp7XLV3urTk2O3wK/dfeYD/ANQtXc87uMYhHYqJ68qy5v723mif7ASVj2neDaXU"
        "XtqOhoaFGN71XUORXr/1ONLyXtHWtKp9qwm21WT3jfgalKxfYtX1edOg7OdXkdQ2t1Byquvku+60kb1jgT02TqTHjmHWTEqRtLZb"
        "bTUULeW0TERV969VAhCl0lzfVCdlfqReXUdsVeJtkoHcKbeT1JvxjELNh9ujoLLQQUdMxNto283eqr1VTOgAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA2QADhWoqKmyczWr5p7jGSNc26WKgqeLqroURfxTmbMAITuXZb"
        "wWqc6S3x11ql33R1FUKxE+Bh3dnW/wBsVVsmpN7pkT6rZu+ifFVLCACvqabazUScNJqRDO1OnyiHmv4IfVuJ67x8m5hY3In80Tv7"
        "E+7ACAVxHXaXk/M7JGnmyJ39j5P0x1huHdrNSmQMXqlND/sWDAFfW9m66XJf881FvtY1erY3ezT8lM3auy/gFA9slXRVFzlT7VbO"
        "5+5M4AwNlwvH8ejay12eipGt6LFEiKnx6md2OQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAB//9k="
    ),
    "brand_2": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAQDAwQDAwQEBAQFBQQFBwsHBwYGBw4KCggLEA4RERAOEA8SFBoWEhMYEw8QFh8XGBsb"
        "HR0dERYgIh8cIhocHRz/2wBDAQUFBQcGBw0HBw0cEhASHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwc"
        "HBwcHBwcHBz/wAARCAIcAhwDASIAAhEBAxEB/8QAHQABAAEFAQEBAAAAAAAAAAAAAAgEBQYHCQMBAv/EAEkQAQABAwICBAYQAwcD"
        "BQEAAAABAgMEBQYHEQgSIbExNTdBUXUJExQWFyJWV2Fxc3SBk5TCMpGhFSMzQlJywWLR4SRDU4KSGP/EABQBAQAAAAAAAAAAAAAA"
        "AAAAAAD/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwCfwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABzEUOnhvHX9mcPNCy9v6vl6Zk3dR9rruYtzqVVU9WeyQSu5vvNyBwt"
        "3cY87EsZNvf+pxRepiuInLq58pe/vk4zfL/Uv1dQOu/N85uRPvj4zfL/AFL9XUe+TjN8v9S/V1A67czm5E++TjN8v9S/V1Hvj4zf"
        "L/Uv1dQOu/N85uRPvk4zfL/Uv1dR74+M3y/1L9XUDrvzfObkT75OM3y/1L9XUe+PjN8v9S/V1A678zm5Ee+TjN8v9S/V1Hvk4zfL"
        "/Uv1dQOu3M5uRPvk4zfL/Uv1dR75OM3y/wBS/V1A678zm5Ee+PjN8v8AUv1dR75OM3y/1L9XUDrvzObkR75OM3y/1L9XUe+TjN84"
        "Gpfq6gddub7zciPfHxm+X+pfq6j3ycZvl/qX6uoHXbm+83Ij3x8Zvl/qX6uo98fGb5f6l+rqB135vnNyJ98nGb5f6l+rqPfHxm+X"
        "+pfq6gdd+b5zciffJxm+X+pfq6j3x8Zvl/qX6uoHXfm+c3In3ycZvl/qX6uo98fGb5f6l+rqB135vnNyJ98fGb5f6l+rqPfJxm+X"
        "+pfq6gdd+b5zciffHxm+X+pfq6j3ycZvl/qX6uoHXbm+83Ij3x8Zvl/qX6uo98nGb5f6l+rqB125vvNyI98fGb5f6l+rqeWTuzjJ"
        "iY92/Xv/AFPqW6Zqq5ZdXPlAOvfOJfUb+hJujWd3cF6NR13U8nUc6dQv0Tfya+tV1YinlHP0JIAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAIaeyLeTHb3rP9sploaeyLeTHb3rP9sgjDt3xDpv2FHcua2bd8Q6b93o7lzAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUGteJ8"
        "77GruV6g1rxPnfY1dwJf9ALyC2/WeR3UpTIs9ALyC2/WeR3UpTAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIaeyLeTHb3rP9sploaeyL"
        "eTHb3rP9sgjDt3xDpv3ejuXNbNu+IdN+70dy5gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKDWvE+d9jV3K9Qa14nzvsau4Ev+gF5"
        "BbfrPI7qUpkWegF5BbfrPI7qUpgAAAAAAAAAAAAAAAAAAAAAAAAAAAAENPZFvJjt71n+2Uy0NPZFvJjt71n+2QRh274h037vR3Lm"
        "tm3fEOm/d6O5cwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFBrXifO+xq7leoNa8T532NXcCX/QC8gtv1nkd1KUyLPQC8gtv1nkd1"
        "KUwAAAAAAAAAAAAAAAAAAAAAAAAAAAACGnsi3kx296z/AGymWhp7It5Mdves/wBsgjDt3xDpv3ejuXNbNu+IdN+70dy5gAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAKDWvE+d9jV3K9Qa14nzvsau4Ev+gF5BbfrPI7qUpkWegF5BbfrPI7qUpgAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAENPZFvJjt71n+2Uy0NPZFvJjt71n+2QRh274h037vR3Lmtm3fEOm/d6O5cwAAAABkGibL1fXuVePjTTY/+W58WlmmH"
        "wdmaY916jEVeeLdP/Mg1WNwzwdweXxdQyOf0xC253B6/RTM4moUV1f6blPLn+INYC661t3UdAuxbzseqjrfw1x201fVK22rVd6um"
        "i3TVXXV2RTTHOZB+BmOlcNNc1Kmmuu1TjW57ed2e3+TKcTg7aiInK1GuZ88W6eXeDUo3ZRwk0amPjXsqqf8AdEP3PCfQ58FeTH/2"
        "BpAbezOD2NVTV7k1C5RV5ou0xMf0YVruwdY0Kmq5XZ9vsR4blntiPrgGLD7FNVUxEUzMz4Ihk2l7B1zVaaa7eHVatT/nu/FgGMDa"
        "mFwdrmmJytR5Veem3R4PxXW3wh0mP4srKr/lANLDdNzhDpM08qcrKp5+nkteXwd5RPuXUe30XKQaqGU6vw+1zSKark43t9mnw12Z"
        "639GL1UzTVNMxMVR4YnwwD4HJftI2drOtxFWNh1xb/8Akr+LT/UFhGzsLg9k1RFWZn27c+em3Tz/AKrta4P6dEf3mdk1T9ERANNj"
        "cd7g9p0x/d52RTV9MRMLNn8Icy3Ezh5tq7Mf5a46v9Qa1F21jbWqaHX1c3EuUU+auI50z+K0gKDWvE+d9jV3K9Qa14nzvsau4Ev+"
        "gF5BbfrPI7qUpkWegF5BbfrPI7qUpgAAAAAAAAAAAAAAAAAAAAAAAAAAAAENPZFvJjt71n+2Uy0NPZFvJjt71n+2QRh274h037vR"
        "3Lmtm3fEOm/d6O5cwAAfYjnPZHNtfY3DmiLdvUdWo601fGtY9UdkfTP/AGWThptaNXz5z8mjrYmNPZE+Cqv/AMPz0g+L07D0iNH0"
        "i9FOu5tM/Hp8OPb/ANX1z5gX3iJxy2xw4icKavdupUx8XExpjlT6OtPghH3Wulju/NvVzp2NgYNrn2R1PbKuX1y0NkZN3KvV3r1y"
        "q5drmaqq6p5zVPpl5A3NT0n+IUVRPu/EmPRONTyZttLpcajZyLVrcmmWL+NMxFV7F+LXH09XwSjGR2A6W2MvReJG2KcjCv28nByq"
        "Odu5Hhoq/wCJh+NF2to+zcKvKu12qblFPO5l35iOX4z4IRf6Lu+7W3MncWLqeXNrSqMX3ZPXq+LRVTMRPL6Z5wwzi/xp1TiPqNyx"
        "YuXMbQrNUxZxqZ5df/qr9P1AkJvLpTbY0C5cxtItXNXyaecdej4tqJ+ufD+DTutdK7eedXV7gtYOBanwRTb9smPxlqLa20dc3rq9"
        "nStB0zJ1DUL08qbOPRNU/XPohLPY/sd+8NYx7eTubWsLRoriJ9z2om9cj6/NANAXekJxEuTM/wBv3af9tFMKazx34hWa5qjcuZXz"
        "81cxMJy6X7HJszHoq937o1jKqmOzqUUW4j+Svy/Y7eH17HmjH1rWrF7lyi5NdNcc/TyBDbQOlLvXS7lEZ9WLqNiJ7abtvq1TH+6E"
        "g+G/SC23v+q3g5ExpurVxy9z36o6lyf+mrwT9UsT4oex+br2xh39Q2lqVvX8e1E1TjV0+1ZHVj0R4Jn6IRBycbK0jNuWL1u7j5eP"
        "XNNdFUTTXRVE+D6JB0sp29oWl5N7VJxsezXMdaq7Xyimn6e3shrDevSa2nteu7jafVXq+bR2cseeVuJ/3z/wijubi1ujdeh4GjZ+"
        "o11YOJbijq0Tym9y8E1z/mlgszzBv3W+lhu/PqqjTsbA0+3M9nKj2yrl9csTu9ITiHXPP+37lP0U0RENXANo2ukNxDt1c/7fuVf7"
        "qIllmidLDeGDco/tLHwdQtRMc+dv2url9cNBAJ4bB6R+1d5128TLqnSdSrnqxayKviVz9Ffg/mzHdewsHcNmrJxqbdnNmOdNyiPi"
        "1/X/AN3N+KppmJjsmEoOjtxwvWL1G19x5vWxupM4uVeq/wAPlHOaKpnzegG9Nq8NsLSKacrU4oyMqPjdWf4KP+62b4487P2J1sar"
        "LjOzqOz3Nh8qur9Ez4IaE419IbL3FkZOh7av1Y+j0zNF3Io7K78x6J81Pej1XcqrmZqmZmZ5zM+cEi9f6XG4Mq5XTo+l4eFa/wAt"
        "V3ncr/HzMNyuklxDya5q/tii1/027FMQ1IA25i9JPiHjXIqnV7d2I/y3bFMwzzbnS81Wxcoo17SMfKtdkTcxqupX9fLwIzgOjOy+"
        "Ju1eJmBNGDk2671VP95hZHKLlP8A9Z8P4MY3zw7jT7dzUdKpqqx47blmO3qR6Y+hBrS9XzdFz7GdgZFzHyrNUVUXbc8piU8OCPFa"
        "zxO27Vay+rTrOFEUZVE+C5E+CuPonzg1VKg1rxPnfY1dzP8AiFtmNA1eblmnliZXOuiP9M+eGAa14nzvsau4Ev8AoBeQW36zyO6l"
        "KZFnoBeQW36zyO6lKYAAAAAAAAAAAAAAAAAAAAAAAAAAAABDT2RbyY7e9Z/tlMtDT2RbyY7e9Z/tkEYdu+IdN+70dy5rZt3xDpv3"
        "ejuXMBUYOHd1DMsYtmmart6qKYiPpU7ZnCfb/t+Vd1a7T/d2fiWpmPDVPhn8AZ1cuYHD7aF7IvVRRjYFmblyr/VPL/mXPHem6sze"
        "W5M/Wc2vrXsq5MxH+inzUx9UJIdK/iFNq3ibPxLnKq5EZGZNM+CP8tM9/wDJE8AAAAHraybtmi5RbuVU0XY6tcRP8UeiWa8J+GOs"
        "cXN6YG29GtTN/Iq6167P8Ni1H8VdX1Qwi1bqu3KaKaZqqqnlER4Zl1r6HnAy3wm4e2dR1HHp98muUU38iuafjWbcxzptc/6z9INi"
        "cHOCG1+C+37em6Fh0zlVxzyc+5ETev1fTV5o9ENmeAAAfJmIAmIlyc6dmh4Gjcds2vBt026s3FtZF+miIiPbJjtnl6ZdMeI/FDbP"
        "CzQL+sbj1Kzi2bcT1LU1R7Zeq81NNPhmZcceMvEjJ4s8RNZ3Tk0e1RmXeVm1z/w7VPZTT/IGBAAAAAAPtNU0zzieUvgBM8wAAAAA"
        "GyOBm7bm0eIukZEV8sfLuRi3459k019nfya3e+FkVYmZj36P4rVymuPrieYOjvEfS6dS2xkXOUTdxv72ie9HXW/E+d9jV3JOTVGp"
        "bPiur/38GKp/GjmjHrkctIz4nwxZq7gS+6AXkFt+s8jupSmRZ6AXkFt+s8jupSmAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQ09kW8mO"
        "3vWf7ZTLQ09kW8mO3vWf7ZBGHbviHTfu9Hcua2bd8Q6b93o7lzB649ivKv27NuJquXKoppiPPMpBUV4ewtnXL9+qKMfAsVXbtXpm"
        "I5z/ADlrThZon9oa5OZcp52cOOtHomufBCzdK7ef9l7aw9u497lk6lX7Zeppnti1T6frkEUd47kyd27j1HWMqqZu5d2quIn/AC0+"
        "aPwhYiZ5gAAAPtPh7fACQnQ64TRxO4uYFzMsTc0bRI93ZXOPi1TTPxKJ+urt/B13opiiiKYiIiI5REeZGHoN8MPeLwksaxk2po1L"
        "cdXuuvnHbTa8FuP5dv4pQAI99K7pBXOB20Mb+yZsV7n1O51cS3ep61NFET8euY/pH0pB1eBzW6TfCji7xn4u6xnaftHULuj6fyxM"
        "KqZppom3EdtUc5889oMSq6fvFmYmPbdJifTGJHOGOan01uMup2KrM7oosU1Ry52MS3RVH1TELFqvRS4v6RiV5WTsnUJtUdtU2ppr"
        "mPwiebUGdgZWmZNzFzLF3HybVXVrtXaZpqpn6YkFz3Ju/Xd35s52u6vm6llz/wC5lXqrkx9XPwLIAAAAAAAAAAAAAAAD9W6ZruU0"
        "x4ZmIfleNq4FWqbk0jDpjnVfyrdHLlz8NUA6M4n/AKXZNiJ8NGn0+H7NGjW556Rnz6bNXckxuquNP2jnRz5e148W4mPwhGfW/FGd"
        "9jV3Al90AvILb9Z5HdSlMiz0AvILb9Z5HdSlMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAhp7It5Mdves/2ymWhp7It5Mdves/2yCMO3"
        "fEOm/d6O5c1s274h037vR3Mm2/ptWr6zh4cRzi5cjrfRHnBurh7pdOjbZs3LsdW5fib1cz4Yj/xCDnGneFW8+IOq51NfWxbNfuex"
        "y8HUpnl/WecpocY900bH4capk2p6t6u17lx+Xhiqrsj+UOd1VU1TMzPOZnmD4AAAAzfhFse9xF4jbc25ZpmYz8uim5yjnytxPOuf"
        "/wAxLCE3vY6dhU6ju7cG78i3zo0uxGLjzMdntlztmY+mKY5fiDorpenY+k6diYOLbpt42Laps26KY5RTTTHKI/oqwA8L5yj0PoD5"
        "yhz39kZ2nomDd2nr2NjWrGsZlV2zert0xE3qKeUxM+mY5+H6XQDOz8bTMS9l5d+3YxrFM13LtyqKaaKY8MzMuRvS841WuMHEuudL"
        "vVXNvaPTONhz5rk8/j3Pxn+kAj4AAAAAAAAAAAAAAAA2v0dND/tvinpHOnnbw+tk1/VTHKP6zDVCVnRC2t1adb3HdpnlPLEsz/Wr"
        "/gG7uKud7l237RE8q8m5FP4R2yj9rXifO+xq7m1OLeqe6dWx8GmfiY1HWq/3Vf8AhqvWvE+d9jV3Al/0AvILb9Z5HdSlMiz0AvIL"
        "b9Z5HdSlMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAhp7It5Mdves/2ymWhp7It5Mdves/2yCMO3fEOm/d6O5tjhJpnujVsnNqjnGPb6"
        "tP1y1PtzxDpv3ejuSF4U4Hubbc3pjlXkXJq/COyAaL6Xm6OeRom3bdfOKKZy70RPnnsp/wCUWWzeP2vf2/xR1y7TXNVrHrjHo7fN"
        "TH/fm1kAAAAD7T/FDrX0HtoxtjgPpOTXb6mRrF65m1845TymerT/AEp/q5MY1qb9+1ap8NyqKY/GeTuXws0OnbfDja2lRTNM4mnW"
        "LcxPhirqRz/qDLnlkXqMexcvXaoot26ZrqqnwREdsy9WqeklvCNk8Fd36nTX1MicSrHsdvbNdz4scvp5TP8AIEIN19PXiDpW+tfp"
        "0adLydAt5Vy3iWcjGmZiimeUTziYnzPxX7ItxBqwqLdOhaFTlxPxr3UrmmY+inn2fzRUwdqa9rMVXcHSNRzIme2uzj119v1xC7ZH"
        "CffOLYpv3to63RZq8Fc4VzlP9AZhxQ6TfEXi1ZqxNb1mbOl1TznBwo9qtT9fLtq/GWn5nmqM3AydOv1WMqxdsX6J5VW7tE01R9cS"
        "pgAAAAAAAAAAAAAAAAfu3bquV000xM1TPKIjzy6KcJ9t29kcONKw7kRRcpse6Mif+qqOtKGXAvZ1W8uIWmY9VEzh4lcZN+eXOIpp"
        "7Yj8Z5JscSdXjSdt3LNuerdypi1TEeanzg0tr2o1atq+ZmVT/i3JmPojzMf1rxPnfY1dyvUGteJ877GruBL/AKAXkFt+s8jupSmR"
        "Z6AXkFt+s8jupSmAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQ09kW8mO3vWf7ZTLQ09kW8mO3vWf7ZBGDbviLTPu9Hck7tqiNL2diVfw"
        "zaxZuTP4TKMe3fEOm/d6O5KCzHtmzuVPb1sGqI5ef4kg5u7izatR1zUcuqua5v5FyvrT5+dUytj3zKJt5N6mqOVVNcxMfi8AAAAA"
        "XTbduL24dJtzy5V5VqJ5/wC+HeLApijCx6af4abdMR/KHBDCyasPMx8ijn17Nym5HL0xPP8A4dxuFe8MbfnD3buv4t2m5Rm4luuu"
        "aZ58q+XKqPwmJBmKg1bRNP17Eqw9Tw7GZiVTFU2b9uK6ZmPBPKVeAo8XSsLBtU2sXEx7FunwU27VNMR/KFTNqmqnqzETHomOx+wG"
        "h+krwH27xP2Bq+ROn49ncOBj15OJm2qIpr69NMz1apjw0zy5OPddM0V1Uz4YnlLtnx73xhcPuE259ZzblNPLErs2aZnlNy7XHVpp"
        "j8ZcTLlU111VT4ZmZB+QAAAAAAAAAAAAACPCNjcGeHN/iLu2xi1UVRpmNMXsu5y7Ioif4frnwAkx0X9je93Zlet5NmaM/V6utE1R"
        "2xZj+H+fbL88StejV9dmxZq542JE249E1eeWyt461Y2ntymxi0027lVEWMe3T2dWIjlz5fRDQVVdVdU1VTzqmeczPnB8UGteJ877"
        "GruV6g1rxPnfY1dwJf8AQC8gtv1nkd1KUyLPQC8gtv1nkd1KUwAAAAAAAAAAAAAAAAAAAAAAAAAAAACGnsi3kx296z/bKZaGnsi3"
        "kx296z/bIIw7d8Q6b93o7kk+H+o0artXFoqmKqrMTZrj6kbNu+IdN+70dzYvD3dVO39Smxk1csLJmIqn/TV5pBF/i7tO7s/fusaf"
        "XTPtVV6q9Zq5dlVFc847+TBU/ONHCPH4o6NbyMO5bt61iUzOPen+G5TPb1Jn0fSg7ubaer7R1G5gaxg3sXJonlyrp7KvpifBMAso"
        "cp9BykAOS9be2prG6cyjE0nT8jLv1T4LdHOI+mZ8EAs0dnbySg6KvSpv8FsmrQdfou5W0cu515ijtuYlc/5qY88T54Vm1OibTc25"
        "k1a/n1Wdbv0f3NFmedGPPh+N/qaG3xwx3FsDOuWdVwLsWYqmLeTbjrWrkemJ831A7RbM4h7Z4g6Za1Hbms4moY1ymKv7quOvTz81"
        "VPhiWUODGibm1nbWT7q0fU8zAv8Anrxr1VuZ+vlPa2Zg9KnjBp2NTj2N8al7XEco6/Vqn+cxzB2amqKYmZmIiPPLWPEjpA8P+FuD"
        "dv67uDF900RPVwsauLt+5PoimP8AlyW1/jzxJ3PFdOp7y1e9RXHKqmm/NuJj0cqeTArt7I1C/VXdru3r9yec1VTNVdU98g3n0kOk"
        "vq/HbVbdii1OBtnCuTVi4UVc5rn/AOS56au5oTtlt7hz0fNzb2v2r+VYr0zSZ7asjIp5VVR/00+Gfrbz3/0ZNH1HbGNZ21TGLquB"
        "b5U1Vz2ZP0VT6fpBC0Xrce1NX2pnV4er4F/Ev0z4LlPKJ+mJ8EwsvIAfeU+g5T6AfDk98TCyM6/RYxrFy9drnlFFumapmfqhvrhp"
        "0Y9a3Bds5u5Yr0vS+yr2mf8AGuR6OX+X8Qa94WcLdT4l67bxceiu1p9uYnJypj4tun0R6Zn0K/jZwyr4b7pqx8emurSsmmLmLcq9"
        "HgmmfpiU3cXF27w00Czi4tq3h4NmOVNFEc6659PpmfpUe8tn6HxX2rOLkTTctXY69jIo5dazXy7Jj/mAc4Bn3EDhHuTh9m3aM/Cu"
        "XcGKp9rzLUda3XHpnl4J+iWBdvoB8DlJyAH2KZmeURzmfM2NsHgpujf1+1Vi4VeNp9U/HzMiOrREemOf8QMR2xtjUt3axjaVpePV"
        "eyr9URERHZTHnmZ80Qn5w32FpvCbaHubr0Tf6vtuZlTHLr18u6PBEPxw84Ybf4UaRXVj8q8qqnnkZ17+Kr6I9EfQw7fm+qtwXZws"
        "KaqNOtz2z4JuT6Z+gFl3duS5uXVq8mZmMej4tqifNT/5WAAFBrXifO+xq7leoNa8T532NXcCX/QC8gtv1nkd1KUyLPQC8gtv1nkd"
        "1KUwAAAAAAAAAAAAAAAAAAAAAAAAAAAACGnsi3kx296z/bKZaGnsi3kx296z/bIIw7d8Q6b93o7lzWzbviHTfu9HcuYM82dxGvaH"
        "TRh58VX8KJ5U1f5rcfR6YbHybO1t/YEWsyzhZ9mqP8O9TE1U/wA+2EfH7t3blqqKqK6qao8E0zyBsLVOjDsHUbk12sbLw+fbyx7/"
        "AMX+vNbaOibsqmqOeTqtUej22n/ss2Lu3W8OIi1qWRER5pq596pnfm4Zjl/aV3+UAy7Sejjw/wBHqorq0uvKqp8FWVdmef4Ryhm1"
        "F/bGzMOLePTg4NqmOUW7FMRM/hHbLRuVuXV8yOV7Ucmqn0deeS11V1VzzqqmZ8POZBtXP4v9XUKIw8LrYVM8qprnlVVH0ehl2BuX"
        "b27cObF2rHuU1xyrxsmmP5cp8KPb7FU0zExMxMeeAbS1/o6bB3BcruxpteFcq8NWHc6sfy7YYjd6Iu2Kq5qt6vqVFEz2Uz1Z5f0U"
        "GHubV9PiKcfUMiimP8vX5x/JdKOI246I5e75n66I/wCwKzT+ijsrGmmrIv6llTHhiq7FNM/hEM90HhfsjZtNNzD0jCs10dvt1/49"
        "X186mr72+9w3+fW1K7H+2Ip7lmytSy82rrZGTduz/wBdUyDdWu8StI0iibeHPuu/HZFNv+Gn65YnpHFnNtZ1c6lbpuYtyrwW45Tb"
        "j6PS1vM8wEhLtW1994PtOVbws+zVH+HfpjrU/wA+2GvNZ6L2xdUuVXce1l4FVX+XHu/Fj8J5sBouV2p50VTTPppnkvOLvDXMOIi1"
        "qV/lHgiqefeD0/8A5C25z8eahEf7aV50vorbIwZpryas/NmPDFy7ypn8IhRRxI3FEcvd0TPp9rpUeTvjX8qKor1K7ET5qPi9wNv6"
        "PtPaGxbH/oNP0/AimP8AEmI6/wD+p7Vl3DxVxMSK7OlUe6bvg9tq7KI/7tP38q/k1da9euXKvTXVMvIFfq2s5utZU5Gbfqu3J8HP"
        "wR9UeZc9sbwzts3v7mr2zGqnnXYqnsn6vRLHQG/9M3loG58b2i/VZpquRyrx8mI5T9Hb2SxnXej/AMP9yVV3p0qMa5X/AO5hXOp+"
        "PLwNTxPKeceFX4eualgdmNnZFqPRTXPIF3yeiNtW5dmqxqupWrc+CmZpq5fjye+F0S9n2apnJz9TyI80demmO5T2eIG4bPLlqNcx"
        "/wBVMSXOIG4rvPrajXHP/TTEA2Ht/gtsXanVu4+i41V2jt9uyp9sn+vYu+s760Pb1r2qi7Rdu0xypsY8RMR9fmho7M1zUdQmfdOb"
        "fux6Kq55KCZmfCDJtzb21HclyablftWJH8Nmjwfj6ZYyAAACg1rxPnfY1dyvUGteJ877GruBL/oBeQW36zyO6lKZFnoBeQW36zyO"
        "6lKYAAAAAAAAAAAAAAAAAAAAAAAAAAAABDT2RbyY7e9Z/tlMtDT2RbyY7e9Z/tkEYdu+IdN+70dy5rZt3xDpv3ejuXMAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAABQa14nzvsau5XqDWvE+d9jV3Al/0AvILb9Z5HdSlMiz0AvILb9Z5HdSlMAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAhp7It5Mdves/wBsploaeyLeTHb3rP8AbIIw7d8Q6b93o7lzWzbviHTfu9HcuYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AACg1rxPnfY1dyvUGteJ877GruBL/oBeQW36zyO6lKZFnoBeQW36zyO6lKYAAAAAAAAAAAAAAAAAAAAAAAAAAAABDT2RbyY7e9Z/"
        "tlMtDT2RbyY7e9Z/tkEYdu+IdN+70dy5rZt3xDpv3ejuXMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQa14nzvsau5XqDWvE+d9j"
        "V3Al/wBALyC2/WeR3UpTIs9ALyC2/WeR3UpTAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIaeyLeTHb3rP9sploaeyLeTHb3rP9sgjDt3"
        "xDpv3ejuXNbNu+IdN+70dy5gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKDWvE+d9jV3K9Qa14nzvsau4Ev8AoBeQW36zyO6lKZFn"
        "oBeQW36zyO6lKYAAAAAAAAAAAAAAAAAAAAAAAAAAAABDT2RbyY7e9Z/tlMtFfpy7B3JxB2BomDtrSMnU8uzqHttdvHp60009We2Q"
        "Q+274h037vR3Lmo8HhrxpwcLHxaeHOoVU2aIoiZtzznk9/g/41/Nvn/lyD1Hl8H/ABr+bfP/AC5Pg/41/Nvn/lyD1Hl8H/Gv5t8/"
        "8uT4P+Nfzb5/5cg9R5fB/wAa/m3z/wAuT4P+Nfzb5/5cg9R5fB/xr+bfP/Lk+D/jX82+f+XIPUeXwf8AGv5t8/8ALk+D/jX82+f+"
        "XIPUeXwf8a/m3z/y5Pg/41/Nvn/lyD1Hl8H/ABr+bfP/AC5Pg/41/Nvn/lyD1Hl8H/Gv5t8/8uT4P+Nfzb5/5cg9R5fB/wAa/m3z"
        "/wAuT4P+Nfzb5/5cg9R5fB/xr+bfP/Lk+D/jX82+f+XIPUeXwf8AGv5t8/8ALk+D/jX82+f+XIPUeXwf8a/m3z/y5Pg/41/Nvn/l"
        "yD1Hl8H/ABr+bfP/AC5Pg/41/Nvn/lyD1Hl8H/Gv5t8/8uT4P+Nfzb5/5cg9R5fB/wAa/m3z/wAuT4P+Nfzb5/5cg9R5fB/xr+bf"
        "P/Lk+D/jX82+f+XIPVQ614nzvsau5U/B/wAa/m3z/wAuXjl8OONOXi3rFXDjUKabtE0zMW57OYJd9ALyC2/WeR3UpTI7dC/ZuvbF"
        "4OUaVuLS8jTdQjUL1z2i/HKrqzFPKeXoSJAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB//Z"
    ),
    "brand_3": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAQDAwQDAwQEBAQFBQQFBwsHBwYGBw4KCggLEA4RERAOEA8SFBoWEhMYEw8QFh8XGBsb"
        "HR0dERYgIh8cIhocHRz/2wBDAQUFBQcGBw0HBw0cEhASHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwc"
        "HBwcHBwcHBz/wAARCAIcAhwDASIAAhEBAxEB/8QAHQABAAICAwEBAAAAAAAAAAAAAAcIBQYBAwQCCf/EAEcQAAEEAQIEAgYIBAMG"
        "BQUBAAABAgMEBQYRBxIhMUFRExQiYXGBCBUjMkJSkbFiocHRFjNyFyRDU4LhJURVkrI0VGOT8PH/xAAUAQEAAAAAAAAAAAAAAAAA"
        "AAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8Av8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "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"
        "PEl7YAeWljquOrsr1II4IW9mRtREQ9QAAxeZ07jNQVlr5KnFZiVNkR6dU+C90MoAIO1D9HipYe+XC3311XtDOnM1Pn3I9yfBTV2P"
        "cvJSjtR/mgkTr8l6lszjbcCmMnDzVULuV2Du/KNVO2vwz1ZaXZuEtp/rTl/cuTsg5UUCsGI4Bakuq1bslalGvdHO53bfBCUdMcEN"
        "PYJzJrbX5Ky3rzTdGIv+kk8AdcMMdeNscTGsY1Nka1NkT5HYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAH//Z"
    ),
    "brand_4": (
        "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"
        "2tMclyI8qoZ0AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQaF4o679g0anBtVbXsydp27xTHdxeOjZfEDV/wCLcTZMRVvaxv6Kjb4d"
        "/wB2sgnHeE0I7wmCdHm3PhLgO9xDajMyrlVjBmdqYp+/c+MekNU0zF+26hjY3lduU0z9Xo/Fx6MTHtWLcRFFumKaYj0gGE03gnRN"
        "LiPY4FqquPx3I55n6s9RaotUxTRRTTTHlTG0JgGwAAAAAAAAAAACm0eioCk0U1RMTETE9JiWKzuGtJ1GJjJ0/Hub+fJtP1hlgGg6"
        "h4V6femasHKv4lXlTvz0/SWp6l4e69gc1Vq3azbcdd7U8tX0l2o23B5uv03MS7NrKs3LF2Pw3KJpQqmPJ6KzNOxc+1NvJx7d6iem"
        "1dMS0jWPCzCyIquaZfrw7s9rc+9b+neAcqRq7svrHDGr6BVM5eLVXZ8r9n3qP19GG5oqjeJifkAjX91JC5PaAQQq7wmhMT1kG9eF"
        "utzg6vcwLlW1rLj3Ymfxw7TDy/i5NeFlWci3O1dquK4n5PSml51GpafjZVE703qIq/YH2AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAM"
        "br+o06Vo+ZlzO3srczHz8mSaB4s6hOLw9Rj0ztVk3Ipn5R1Bxaq5VduVV1TvVXM1T+qS1C7vuCUSuLULkTvAPr0zLnA1DGyo/ubk"
        "VPR2Dl28/FtZFqqKrdymKomJ3eZ22cMca5vDtMWdvb4c9fZVT1p+Ug7oNEo8UtKqtc02cimvb7vLv+7EZ/irfuRNODh00R+e7VvP"
        "0B1JauZNqzG9y5TRHrVOzhuZxrredvz5tVumfK17rD3MvIyJmbt65XM9+aqZB3nI4m0nG39pn2I29Kt2Ovcf6HZ//Kmv+WmXE9oV"
        "B16vxL0mnfloyK/lSsV+J2BH3cXIn6OWUJA6fPifif8A6d76wrHifh+eHe+sOXgOqUeJmn1d8bIj6Ppt+I2kV9Kov0fGaXIomY8l"
        "dwdos8c6Ldj/AOVNH81Mw++xxHpWRt7POszM+XNs4TujvO/oD0RbyLV2N7dymqJ86Z3XN3nm3lX7MxNu9comPSqYZTF4t1nE29nm"
        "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"
        "RwBw5kfe0uzE+tO8NlAaTX4V8OVz0xbtP8tyVqfCXh6fwZP/APRvYDRqPCjhymY/oL0xH5rk9X3Y/hzw3Y2n+G0VTH56pltYDGY3"
        "Dmk4cbWNPxqPlbiWQot0W6YpppimI8ojZMBSIiFQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB//Z"
    ),
    "brand_5": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAQDAwQDAwQEBAQFBQQFBwsHBwYGBw4KCggLEA4RERAOEA8SFBoWEhMYEw8QFh8XGBsb"
        "HR0dERYgIh8cIhocHRz/2wBDAQUFBQcGBw0HBw0cEhASHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwc"
        "HBwcHBwcHBz/wAARCAIcAhwDASIAAhEBAxEB/8QAHAABAAEFAQEAAAAAAAAAAAAAAAcBBAUGCAID/8QARRABAAIBAwEGAwUFBAgE"
        "BwAAAAECAwQFEQYHEiExQVETImEIFDJxkSNCgaGxQ1KSwRUWJDNTYnLRFyY0gjZFVGOE4fD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA"
        "/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8A7+AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAADmPc5j3ADmPcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABTn"
        "6AqpypzyAc8gAAApxBxHsqApxBNY95j8lQHie/H4Z5/M+LaPxVn84ewCt628ph6fC+Gt/GPCfeHzm+bD6d+nv6gux8cOpx5Y+W3M"
        "vsAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAApycqAApM8eYKkzw1zf+tdq2CsxnzRfPEeGKnjZF+9dqG6bh3s"
        "ekiulwz4fL4zIJl1u7aPb697U6nHi48eJt4y1bXdqGyaSZrjyXz3j0rXiEH6jW6jWWm+ozZMtpnnm1uXwBKur7Y7T3vu23zWI8pv"
        "bnljMva9vEz+z0+mrH1rMo9Ab9/4ub5/wtJ/gn/u+mPte3eJ/a4NNMf8tZj/ADR6AlfSdsXjEajQTPPrS3HDYdv7T9k1loplyXwX"
        "nyi0cx+qBwHUWj3TR6+InTanHl/6bcrzmPdyxpddqdFbvafPkxW/5LTDd9i7Uty0FsdNdEanDHhM+VuATgNf2LrHa9/xxOnzxXLP"
        "niv4WhsHPILXPpIv81J7l49YW+PW202T4eojifS3pLJPlm0+PPWa5KxMf0B9aXreOYnmHpgr5Mu0ZI78zfTzPEW8+GX02opqKRal"
        "omPeAfYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABSZV5eQAYrft/0mwaK2o1OSI/u19bT9AXmu1+n27T31Gpy1x4q"
        "+dplEXVfadn1s5NNtfOHB5Tl/et+Xs1fqfq7WdS6m1r3mumiZ7mPnw4+rXwe8uW+a83yWm17eMzM+bwAAAAAAAAAAAPeHNk0+SuT"
        "Fe1L1nmJrPEpJ6U7UMultTS7r+0xT4Rm9a/mjMB1NpdZh12GubT5K5MVo5iayuHO3SvWWs6a1FYracmkmfmxWn0+id9n3rS71oqa"
        "nTZYvW0RNq+tZ9pBkMmOuStq2iJrPnEtb1MZdizxkrzbR3n/AANmfPPgx6nFbFlrFqWjiYkHjSaumqxxalomJ9YXLSoyZem9xjT5"
        "bTOkyz+ztPlH0/Nt+nzVz44tWeYn1B9gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACR5AB8s+fHgxXyZLRXHSObTPpALPe"
        "950+xaDJq9TfilY8I959nPXUfUeq6k199RnvMY48KY48qwyXW/VeTqPcr1x2mNHhma46c+E/VqoAAAHPAAAAAAAAAAAAADPdL9T6"
        "jprX1zUtM4LeF8cz4TDAkxyDp/at10+76LHqtNki1Lx5e0+y/QD0F1bk2DcIw57TOjzzEWj+7PpKe8eSuWlb0tFqWjmJj1BZbxtm"
        "PdtHk09/C0+Nbf3Z92sdNbzk0mqybZq7cZsM8ePh3o927tG682y+CMW9aWJjLg/3sVj8Vff+AN5paLxzD01/preabno8V4tE8xz4"
        "NgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABSZUJnkARh2pdUTp8UbTpsnGS8c5ZrPlHskPdNwx7XoNRq8s8Uw0m0/VzVu2"
        "45d13HUavNbvWy255BZAAERNp4r4zI3rs26YrvG421eppzptPMTET5WsDJ9IdmVddgx63dZtWlvGuKPCZj6pAw9EbBhpFZ2zT3+t"
        "q8yz9axWIiI4iI4egaD1V2ebbqNqz30Glrh1NKzakY445+iELRNbTExxMTxMezqu8d6vE+U+Dnnr3ZZ2XqDURWvGHNPxKceURINZ"
        "AAAAAAAAAAAAjw8kzdl3VE67Sf6L1N/2+H/d8/vV/wD0hlkNj3TLs254NXhmYtS0TPHrHrAOnny1Gnx6nBkw5Ii1MkTWYnyl8tv1"
        "uPXaPDqMcxNMtYtHH1XQIj2HUZel+pNVtGa09ytpnFM/vVn2SzgyRlx1tE+EwjHtZ0FtH9w33BHz6e8Uyz6RWfKf1bf0lu1dx2/H"
        "bvRMzANkAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJFJBQkPzBGna3vU4NDp9ux2+bNbv249IhDjZuv8Ac53TqTVzFp7mKfhx"
        "Htx5tZAAA458HQvQG2127pnSx3eMmWO/b83PlJ4vX6zDp7ZqVptWkrWPCMdf6AvgAEf9qex/f9nrrcdeculnmePOYlID4a3S01ul"
        "zYLxzXJWaz/EHLAv960E7Zumq0vpjvMR+XosAAAAAAAAAAADyAE0dlG8zq9ryaDJae/pp+WJ/upGQB2b7nO3dSYazbjHqI7lk/gw"
        "/VG2Y942HX6PJXvVyYreH1iOY/mizsn3m9aW0eeeMuC3ctE+kwmviJ83PFf/AC12obpo/wAMZ7xniPT5/EHQ9J70c+70tNuzfH0t"
        "L+8LsAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB5n8T08esgqttyzRp9Bqcszx3cdp/kuWu9a6idN01r8nP7nHj9ZBzzqs86nU5"
        "s1vO9ptL4n9QAAFYnu2ifZ0r0pq413T+hzxP4sccuaeOUy9k29Rqdvzbde37TBPerH/KCSQ5AGP3neNPsmhy6rUWiK1ieI/vT7Lz"
        "Pmrgw3yXnitY5mXPfWfVeo6k3C3EzTSY5mKU58/rIMPvG423XctRq7RMTltzET7LEAAAAAAAAAAAAAXW25502v02Ws8TTJWefpy6"
        "e0meup02HNX8OSsWhyvEzE8x5w6U6Tz/AHjp7bbz+KMNYn84gGac+dslZ2vr/Zdd4RGrxzXn37vDoNBP2icUYo2DWePOPLNf1kEr"
        "9Jar7ztuKefRsLQuzbV/H2vD7TXyb6AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA+VZ70z9H1fLFx83vyD207tLyzj6T1lY8rcR"
        "/NuLTO02k26U1cxHhXiZBAgR6gAADN9J75fYN6waqLcY+e7eJ8piWEJiJ8wdUaXPTVYcefHaLY8lYtEw+yKOy/q6JrGz6u/E/wBj"
        "a39ErRIPGalcuK1LRE1tHExLnjrTpzJ07u+THx/s+We9it7x7Oi2v9WdN4epNsvp7xxmr82K/tYHOIutx2/PtesyabUUmuTHMxMS"
        "tQAAAAAAAAAAAAHRHQMT/qxovpDnd0R0D/8ADGj/ACBsyEftKTanS+329I1dI5Tcg37TWW1OktBSJ4rbV05gGe7Is05Nqw8z+6la"
        "PJD3Y1Pe2vT8zz8qYQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFvhn58n5rhbUnjU3r7xyD7ta690/3npXX4/WaxP6S2VY7zp4"
        "1W16vDb9/HaI/PgHL/qPebFbDlvjv+Ks8S8AAAAA+mDPk02ambFeaZKTzWYnylP/AER1Tj6i26vftEazFERkr7/Vz55slse9anYd"
        "fj1emtMTWfmjn8UewOnBh+neodN1DoMeow2jvzHz0/uyzANN646Kx9R6ac2GK012OPlnj8f0lBeu0WfbtTfTanHbHlpPExMOpmud"
        "T9HaHqXBb4tYx6iI+XLEePP1BzoM51B0puHTue1dTjm2Ln5ctY+WYYMA9eBunZ90nbfdfXUZ6T9zwzzP/NPsDXMewbrlw/Hx7fqb"
        "YeOe/Wk8Mfalq2ms1mLR4TEuqseHHjx1x1pWMcRxFYjwa/vvRG077W05cFceWY8MmOOJgHOg3rqDsy3La+9l0n+1aePb8UQ0jLiv"
        "hvNMlbUtHhNbRxMA8AAAAf1dI9HYJ0/Te3VmOO9ii36w500mL42swY4/fvWP5untt0/3XQ6fD/w6RXj8gXTn37UGt7m17LpOY/bZ"
        "+/xx4+EugnLP2m9xjVdWdN7bS0TOCl73j/qmOAST2N4+7teD/pS+jDsp004tqwf9MJPjyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAWmX5NVjmP3vCV2stxiYxxePOs8gu4UtEWrMT4xPmpjvGSlbx5WjmHqfIHN/We322zqPW4bRx3rfEiPpLApV7Xdm5nS7lSvhP"
        "7PJbj9EVAAAAAAAzHT3UWr6d1tNRp7T3Ofnpz4WhP/T/AFBpOoNDTUae8c8fNTnxrLmhlNi37V7Bra6jTZJrx51nytAOmhrHS3Wu"
        "i6kwViL1x6qI+bFM/wBGzRPPmD46jSYdXitiz465MdvOto5hH+/9lGi1k3y7dlnT5J8e5bxrM/5JHAQZpuynecmrjHnnFTBE+N4v"
        "zPH5Jj2XatPsuhxaXT0iKUjxmPWfWV/wqAABMRMcTDX986N2rfcdvvGCK5Zj/e08LfxbApaeKzM+gOYt822do3XU6Ob9/wCFbiJ+"
        "jHsv1Tqq6zf9bmrPMTkmP8mIAABs3QW2/wCkupNJWa848c96/wBPZ0RHlCLeyPZ5x4NTuV68Tk/Z1n3j3SkA4s7TNz/1m7atZOKe"
        "9i0vc0/EeUTXwl1/1HuuLZNj1+4ZrxSmnw2v3p94ieP5uJOzTHl6m6s1e65Imb6zPbNbn0708g6+7P8ASfA2vFzHlVubD9O6b7tt"
        "+KvHHhHLMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPnqKfEw3r7w+ik+MAx+15ucVsM897HPH8F+wue/3Dcq5J8MeX5bf5SzM"
        "TExEx5SDFdSbTTetn1OktEd61Zmk+1nNur0+TSanJgyVmL0tNZiXVHCHe1PpmdNqY3bT0/ZZPDLx6T7gjMAAAAAAAH002pzaPNTN"
        "gyWx5KzzE1niUodL9qncrTTbvWZ48IzR/misB1Jody0u44a5dLnplpPrWeVzE8uX9u3jXbRkjJo9TkxWj2lIOzdrupxRXHuWmjLW"
        "PCb4/C38eQTANc2rrfZt3rWMOrpXJPnS88cfxlsGPLTNXvUtW1fes8g9g83vFImbTEVjzmfIHpr/AFfv2HY9mz5LXiM16zXHXnxm"
        "Vn1F19tex48lYyxn1MR8uOk8x+qFOoOotZ1FrLZ9Tee7+7T0rAMXlvOXJbJM82vPen85eAAXGi0eTXarDp8VecmW0VrC3Sl2V9MT"
        "e87vqKfLE93Fz/OQSXsW2Y9n2vTaTHXj4dIifz9WRUiOIUyXrjpa1p4rWOZn6Agj7UnWEbN0XTZsF/8Aad2yRjmKz41rHjz/ACaR"
        "2DdOTWuPLanHlPk0DtP6lydpParmnDeb7foLfd8PHlxE+M/q6d7Kun42/bsU9ziYgEnaXF8LDWvtD7ERxHAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAADH7vpfvOlvHrEeD47JrbanTfDyRxlwz3bMraItExPkt9Ppqafv92IjvzzIPust10ODX6DPp9VEThvWe9z"
        "6fVete6z3X/RPT2tz8xFpp3K+8zPgDnrcMNNPr9TixW7+LHktWtveOVurPjPPPMqAAAAAAAAAAAczHkyej6h3PQTHwNZmrEeVe/P"
        "H6MYA2mvaHv9axWNXH+Fj9d1Xu+4xxn1mWYnziLcQwwCszNpmbTMzPqoAAL3adr1O8a7HpdNXvXvPEzEeEAyHSvTefqPdMeCkTGK"
        "vjktx4RDojQ6LFt2lxabBSK4sdYrDFdLdNafpvbq6fFETmnxyZOPG0s8Ahj7RHaPXono/JotJm43bdOcWKKz41rP4rJV37e9L07t"
        "Wq3LW5K49NpqTe1rTx/D83A3UXUGu7Xuv8255YtOkrf4enxz4xWkT4fxBtHYt0hk1urpqc1Zta89+1pjzl2hsWgrotHjrERERCNu"
        "yvo+m1aHDa1OJ4hLtaxWIiPKAVAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAeVZUARL2vbrE20m3Vt4x+0t9UsZMkY62mfDi"
        "Jnlzd1bult337V6ibc0m01p9IgGEAAH0w4M2ot3cWK+S3lxSOZZHUdN7ppNLXU5tHlrhn97u+X5gxQcAAAAAAAAAAAAf/wBw2zpf"
        "oPcN/wAlb5KTg0n717R4zH0gGE2bZdZvmrrptJita1p8belY95Tx0l0hpemdJFYiMmqt43yz5/kvti6e0WwaWuHS44j+9eY8bMuB"
        "5PGTJXFSbWtFa18ZmfSFb3ikTMzERHrLlT7Qfbt8adR0l0vqJtmv8mq1WKfCPSaxINX+0H2tZOu95jpbYs9p2nTZOM+Sk+Ga8eHH"
        "5Ng7GezqaVxZ8mLxmYnyaR2Tdm2XXajHnzY5mZnmZn1n3dkdLbBi2nR46VrFbRAMxtmiro9PWlYiOI4XykRxHCoAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAKT5ApAANc643ONq6d1eXni96/Dp+cue8Gl1GtyxXFivkyX9Kxy6V3fYtHvlMdNbj+JjpPPcnyl9d"
        "HtGi2+nc02mx4qx6VqCEdr7Nd53Huzkx101J/wCJ4S3bauybb9NFba3LfPfzmI8IhIkRwqDHbfsO3bZWK6bS4qcfvd3x/VfZcWPN"
        "jnHkpW1J86zHMS9gI+6j7LtFuM3zbfxp9Rbxmv7sz/ki7eekt02O8/eNLaccf2lPGrpJ4yYaZYmt61tWfSY5BypPy+fh+Y6G3XoD"
        "Zd170200YclvO+LwmWnbh2P2jvTotbEV9K5I5mQRUNz1XZhv+CZ+HgplrHrFohjMvRO+YZmLaG/hHp4g18Zf/Vbd/wD6DN/hlc4u"
        "id8zTEV0N+Z9/AGvnm3PS9mG/Z+JyYKYaz6zeJbFoOx7iYnW63mJ8/hRxIIqiJmeIjmfoz2zdH7tvlq/d9NauK39pfwqmnaugtl2"
        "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"
    ),
    "brand_6": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAQDAwQDAwQEBAQFBQQFBwsHBwYGBw4KCggLEA4RERAOEA8SFBoWEhMYEw8QFh8XGBsb"
        "HR0dERYgIh8cIhocHRz/2wBDAQUFBQcGBw0HBw0cEhASHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwc"
        "HBwcHBwcHBz/wAARCAIcAhwDASIAAhEBAxEB/8QAHQABAAICAwEBAAAAAAAAAAAAAAcIBgkBBAUCA//EAEgQAAEEAQIDBAYHBQUH"
        "AwUAAAABAgMEBQYRByExCBJBURMiYXGRoRQyQlKBscEjYnKS0RUWJDOiQ1Njc4Kywhc04TdGVIOU/8QAFAEBAAAAAAAAAAAAAAAA"
        "AAAAAP/EABQRAQAAAAAAAAAAAAAAAAAAAAD/2gAMAwEAAhEDEQA/AL/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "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"
        "FWeVy9Ejjc78kMoxPCvWucVqUdL5WVHfaWurE+LtjaNBh8fV/wAijVi/ghan5IdtGIibJ0A16YHsk8RcwrVtVaeMiXqtmZFcn4N3"
        "Jb0x2JsZArJNQ6gsWvFYajPRt9268y2WwAj/AEjwU0PolGOxOn6jZ2/7eZvpJN/e4z5rEYiInJE5InkfQAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP/9k="
    ),
    "brand_7": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAQDAwQDAwQEBAQFBQQFBwsHBwYGBw4KCggLEA4RERAOEA8SFBoWEhMYEw8QFh8XGBsb"
        "HR0dERYgIh8cIhocHRz/2wBDAQUFBQcGBw0HBw0cEhASHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwc"
        "HBwcHBwcHBz/wAARCAIcAhwDASIAAhEBAxEB/8QAHAABAAMBAQEBAQAAAAAAAAAAAAcICQEEBgUD/8QARBABAAADBQQFCQUFBwUA"
        "AAAAAAECBAMFBgcYEVaU0QgxN1OSEiEycXN0srPSE0FRYcEUNHWBoRUWIjVCUpEXQ3Kx4f/EABQBAQAAAAAAAAAAAAAAAAAAAAD/"
        "xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwC/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADk3VF1yb0YgoZ0kM88f4Lzcvm5rjxHUUd22FnYzWdjJLLGEvlSQjHrh+"
        "KJ9Tua291V4JOT9Tpc9u2IPZU/y4IPBLmp3Nbe6q8EnI1O5rb3VXgk5IjAS5qdzW3uqvBJyNTua291V4JOSIwEuanc1t7qrwScjU"
        "7mtvdVeCTkiMBLmp3Nbe6q8EnI1O5rb3VXgk5IjAS5qdzW3uqvBJyNTua291V4JOSIwEuanc1t7qrwScjU7mtvdVeCTkiMBLmp3N"
        "be6q8EnI1O5rb3VXgk5IjAS5qdzW3uqvBJyNTua291V4JOSIwEuanc1t7qrwScjU7mtvdVeCTkiMBLmp3Nbe6q8EnI1O5rb3VXgk"
        "5IjAS5qdzW3uqvBJyNTua291V4JOSIwEuanc1t7qrwScjU7mtvdVeCTkiMBLmp3Nbe6q8EnI1O5rb3VXgk5IjAS5qdzW3uqvBJyN"
        "Tua291V4JOSIwEuanc1t7qrwScjU7mtvdVeCTkiMBLmp3Nbe6q8EnI1O5rb3VXgk5IjAS5qdzW3uqvBJyNTua291V4JOSIwEuanc"
        "1t7qrwScjU7mtvdVeCTkiMBcXou51Y7x1mnY3TiDENvW3fNSWtpGxnllhCM0IQ2dUF44dTN3oX9tVP7jbfo0ih1QAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAcm9GLrk3oxBmR0ue3bEHsqf5cEHpw6XPbtiD2VP8ALgg8AAANgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD0UtBV"
        "VsttGmp7W2lsJI2lrGSWMYWcsOuMfwgDzgAsN0L+2qn9wtv0aRQ6oM3ehf21U/uFt+jSKHVAAAAAAAAAAAAAAAAAAAAAAAAAAABy"
        "b0YuuTejEGZHS57dsQeyp/lwQenDpc9u2IPZU/y4IPB9vlJdGHsQ4+ue5sTSVEbsvK1hTfaU9p5E1nPN6Mdv3w2+b+a7miLLeP8A"
        "3754mHJn/h2rmocQXTVSx2TWFXY2kIw/GE8ItjqO0+1prKePXNJLH/mAKi5gdB65ZbhqKjB941sl7WMkZ5KernhPZ2+z/Tt2bYRi"
        "pBXUNRdtZUUdXYz2NVTzxs7WynhsmkmhHZGEYNoIw2wUp6ZOSOyE2YNx03nhslvSys4fd/ptYQ/pEFLU5dGjLfCGa2I7xw/iP9tk"
        "q5bD9opbSmtvIhNCEdk0sYbP5oNTX0Tay0pM88PQs47IW0trZTfnCMn/AMBanRFlv3188TDkaIst++vniYclk5vRj6lA8XdMjMO4"
        "8VX3dlNY3PGnoqy1sLPy6aMY+TLNGENsfKBNOiLLfvr54mHI0RZb99fPEw5K+63Mye4uThZvqNbmZPcXJws31AsFoiy376+eJhyN"
        "EWW/fXzxMOSvutzMnuLk4Wb6jW5mT3FycLN9QLBaIst++vniYcjRFlv3188TDkr7rczJ7i5OFm+o1uZk9xcnCzfUCwWiLLfvr54m"
        "HI0RZb99fPEw5K+63Mye4uThZvqNbmZPcXJws31AsFoiy376+eJhyNEWW/fXzxMOSvutzMnuLk4Wb6jW5mT3FycLN9QLBaIst++v"
        "niYcjRFlv3188TDkr7rczJ7i5OFm+o1uZk9xcnCzfUCwWiLLfvr54mHI0RZb99fPEw5K+63Mye4uThZvqNbmZPcXJws31AsFoiy3"
        "76+eJhyNEWW/fXzxMOSvutzMnuLk4Wb6jW5mT3FycLN9QLBaIst++vniYcjRFlv3188TDkr7rczJ7i5OFm+o1uZk9xcnCzfUCwWi"
        "LLfvr54mHI0RZb99fPEw5K+63Mye4uThZvqNbmZPcXJws31AsFoiy376+eJhyeC+uh7lRh666q87zr71pqGlkjaWtraVcISywh/J"
        "BmtzMnubk4WP1IxzEzwxrmhCFlf97TTUUsdstHTy/Z2O385Ydf8AMHymKp7mtMQV/wDd6xt7G5pbSMtLLbz+XaRkh1TTR/GPW/hc"
        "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"
        "Xbw0/MFRRbrQXiDe67eGn5mgvEG9128NPzBUUW60F4g3uu3hp+ZoLxBvddvDT8wVFFutBeIN7rt4afmaC8Qb3Xbw0/MFRRbrQXiD"
        "e67eGn5mgvEG9128NPzBUUW60F4g3uu3hp+ZoLxBvddvDT8wVFFutBeIN7rt4afmaC8Qb3Xbw0/MFRRbrQXiDe67eGn5mgvEG912"
        "8NPzBUUW60F4g3uu3hp+ZoLxBvddvDT8wVFFutBeIN7rt4afmaC8Qb3Xbw0/MFRRbrQXiDe67eGn5mgvEG9128NPzBUUW60F4g3u"
        "u3hp+ZoLxBvddvDT8wVFFutBeIN7rt4afmaC8Qb3Xbw0/MFRRbrQXiDe67eGn5mgvEG9128NPzBUUW60F4g3uu3hp+ZoLxBvddvD"
        "T8wfF9C/tqp/cLb9GkUOqCreRfRZvfKXHlniKsv6jrrGSntLH7KxsZpZts337YxWkgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD//Z"
    ),
    "brand_8": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAQDAwQDAwQEBAQFBQQFBwsHBwYGBw4KCggLEA4RERAOEA8SFBoWEhMYEw8QFh8XGBsb"
        "HR0dERYgIh8cIhocHRz/2wBDAQUFBQcGBw0HBw0cEhASHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwc"
        "HBwcHBwcHBz/wAARCAIcAhwDASIAAhEBAxEB/8QAHQABAAEFAQEBAAAAAAAAAAAAAAQCAwYHCAUBCf/EAEkQAAEDAwIEBAQDBQUE"
        "BwkAAAABAgMEBREGIQcSMVEIE0FhFCIyMyNxgRVCkaGxFlJictEkU6LBFxglNENzkiY1N2N0grLS4f/EABQBAQAAAAAAAAAAAAAA"
        "AAAAAAD/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwDv4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "FDpUauFyfPPb2UtS/cUoAkee3so89vZSOAJHnt7KPPb2UjgCR57eyjz29lI4Akee3so89vZSOAJHnt7KPPb2UjgCR57eyjz29lI4"
        "Akee3so89vZSOAJHnt7KPPb2UjgCR57eyjz29lI4Akee3so89vZSOAJHnt7KPPb2UjgCR57eyjz29lI4Akee3so89vZSOAJHnt7K"
        "PPb2UjgCR57eyjz29lI4Akee3so89vZSOAJHnt7KPPb2UjgCR57eyjz29lI4Akee3spW13MiKhEJMX20ArAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAARpfuKUFcv3FKAAAApe9GNyvQt/Et7KVTt5mfluRsAXVqUz9K4HxaerVLfKORPVEAufFx+q4/U+/FR/wB4"
        "5a468atY6N4hSaf07JbYKSCjiqHOng8x7nP5s9VTCJymt2+Inic5nN+1bU1ey0Cf6gd2/EsKknapwcviK4no5Gpd7Yue1En+pck8"
        "Q/EtUREvFDH6Ly0bVVfcDu7zkHmtOCv+sHxNe1cagp2r3+BZ0K08RXE6JV5L1QP7ebQtXP8ABQO8vNb3Pvmt7nBzfEpxPXP/AGja"
        "FVOv+xbf1NzeHLjDqjiRetR2rUjaJzrZDDLFJTRLGrudXIqKmV7AdE+e33PvnN9yhWY3PiIBc85vuVtcjk2KEb7FTW8ufcCoAAAA"
        "AAAAAAAAAAAAAAAAAAAAkxfbQjEmL7aAVgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAI0v3FKCuX7ilAAAAUSfQ4jIucEp/0O"
        "/Ihp0TsBdQqxsUJ6F1OgHDnibhkj4xVb1avLLbqblVeioivyavwvI7PzIqYQ3D4pv/ixTbKv/ZUe3p9bjUjG8rETOQLLYWxqj1wr"
        "Vwhckaj0Xb5V6lbMYcqonKidz6iN+lHIqKnN/wDwCPyIqN3XKbYPqwpJtjCoXlRmyIqI52+/oFbyuVEXP+JAIqMRrs8zfyN8+ECP"
        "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"
        "o7i9zuVI50+Z3psmS7SQyS0sT1ReRy5ai+idzydb6Tlu9luUVsrp6aeaN8nkbKyeRG7I7O6dE6H3ROq6O9aJ05XSSeW6rpGLyyL8"
        "yPb8rk/RyKgGN8Or+6r1dxEsciqrrbc0nhXuySNuU/RUMo1A5YK2knVFXzmLEiJ/eTdDSVRd5NE+JhtO9XMpL1I1skirhro5ol5f"
        "4SMRP1NwcTamqt2kKi7UEKz1NomjqXRImVdGjkSRP/Qqr+gGIXK+MYylorZUxvqIqttLPPG3mSKZzkRUx6qmdzZVRpu3W+hWZ9RK"
        "tYjf+8yyKr3O906Y9jnrS9XBVaopoLfzTW+8ah/adHMn0q1fmd/RTeOtbqy0Wm8XSRyK2jp3OTPfGEx+oHsW976iCJfRGoqu9DH7"
        "tLI+vbRwbzTzckap6Z6u/JD2LdI+OwW5HqqTyQse5em6omTH9DTLddR3+5qvNS0T/gadcdFTd6/nnb9AM4gjotOUXIxuX8uXu/ee"
        "vdVMamvFRWVfmfQx68rUROn5lOpLs2Sb4dsiJypzvXOyJ7qRKds8bI6xaOpWlRvmrI1mUVO6J1A997vKjbGi4ToqkyxvVK/CdFau"
        "U7GOWq7Ut/pY62gnbPSS5c2RnRUT/me/Rytt9PU10i7NbytXuvYCZeKxHScibtZuvupPslMsNIjnInO/5lPEhhdWVEbHJlXfNIZZ"
        "G1GMa1OiIBUSYvtoRiTF9tAKwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEaX7ilBXL9xSgAAABGq0RGtX3JJYq92IvZQI7F3"
        "LqFpvUuoBV0B8RdgART6hTnB9yAyo3U+Ip9zkBuE2Q+dBnYBk+ofPyPrQL0f0lZSz6UKgPjkyhj90a2nequkjYx3q9yJ/Up19HWy"
        "aLv7bbUPp69aKXyZo1+Zj+VcKnufnitVW3emp5rtX3CvqPLROaqq3yYz7KoHfFXfbXb41fPdbdH+67zKhqfl6kDRdZSVc9Q+31tP"
        "W0ciL+NTvR7Uci7plPXc4ajtlLG3PwkSu25lViLhPTqb58Md8jor7d9PSSRxy1COrY2JskibIvKnt6/mB0xMxWq17duVcmibU/8A"
        "s/etW6XdGjW2quW4UcaLslFU5dhv5PRyfqb8enM1U7GhuJdPDQcT9PXB0jYnXa2zWuRVXHM9rkkjz+qKn6gax8SU9TLLw/vtuarb"
        "hKslEi5x+LG9sjM/lyr/ABOodOXZl2pqOsjlZPT3CmZL5jd2vXG+P1yYJZ+Hun+IWl6JNV0iXFlHWvmhgdI5vw8qZau7VRVynVFL"
        "OiaeHQVx1RpOhcq26wTRXChhe9XOipZ2qqxoqrlUa5rsZ7gelVcKKS0a2smodPtZSUVPUyS11tavLEquaqebGn7rsruibKeJx6rk"
        "ZodjldyxS3q3xSNT99iztyi+ym15a1k9OydiosUkfO1U6KipsaE8QNT5mmdN26N+XV+oqNvL/eRruZc/wA3Jqu901gstZc5nctLQ"
        "wrK7CdERPlT+Jj3CuofTcNaGvmZ+PXvlq3tb6ue5VwZglnptQ6fr6SsY2SnucLoXtVNuVW8qGoqCsulJwqs+lbdzRamdJJZGucm0"
        "EjFVJJnezWfMi+uUA9vRkf8Ab3UVfUOYjrFbJlbNM121ZU53jT/Az17rsbD19rmi4f6TrbzVs51hRGQQM+qeVdmMT81/lko0Pp+2"
        "6U0xbrFaXI6ioIkj8xV3kd1c9y+quXKqvucp8UdfS8VOKP7JtSpNZ7M9bbb2tXaprZvkfN7oxvMifkqgbq4Q1tJYOHlrl1JdbbRX"
        "K8yz3HklnbEjkkervkRV+ndDMLjdaGvipKShudunjjk8yRY6tn5p6nF/iBqLXduINBZaGCGqtejrXHZGyyNRySTN3fj/AC7Ivvk1"
        "NU2W2KxH/BRRvRN/KVzM/wAF2A/Vqw0vJE6Zzkcsi5RUXKY9D2jljwQw3BNKaqmnrqqe2tuSU9HDPM6RIkZGnNy56Iqu6ex1OAJM"
        "X20IxJi+2gFYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACNL9xSgrl+4pQAAAAs1KZhUvFudMxOAiN6lzsWm+hdQCpFChOp9x"
        "kCk+5PiAAMH30AHwb4PvKMgU4wVtTc+J1K2NyuQLqdD6ABaqoknp5YnJlr2q1U/NMH5v1FIlHcbhRK7amq5oUX2a9U/oh+kjkyh+"
        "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"
        "F0yUtVbI2+ZyplW8yLsuOmSRpDSvE/XHB/8AtY3ifcHakuFJ8Vb6aijjjpo1TP4b05cucuMKu2FMtuPCyvrGK+bUte9/+7iY2ONy"
        "LsqKidUVMkzhnS0/BW1z6cqn1TtPulfU0FQ9HSrEr1y+BcJthd298qBwrdazV93tdNfL7f71URT1L6V7Jrk5krZWfcYsaKitTqmc"
        "GTu4m3zTFlo26cvesrUyDelbPVsqaVjF6phyZXfPXobc194bKrXGrrxqbTt9pLRQ3WVKn4CupnKrZFT53bdOZUzj3MQunhd4lw21"
        "lLS1em7hC1ftslfE5ye/MmAMk4Ia94ocWL7ebXWcQqe1OttNFUN8m1RySVLXKqc2FVOmN/zOg/7K8UUomtoeINnqJfSSrsaZcnvy"
        "yHOnDfw2a307fXX643qntdf5bo2JSSK7CL1RcfUnsdR2KvuNnttJRSySXGphjRslU/DVlXuqAYT/AGa8QVDWyzR6q0Vcab92Ce3S"
        "w59stVVT+KmltSeMjWelq+86fumjLTBerfI6lkmgrXPZHIifUjVT5k3RcZOvodVs+aOop543onXky1f1OR7/AOEFt1u9zu7deVK1"
        "VdVSVUiT0KPw57lXvvjOP0Aw6p8Wup77QU1Gt+dZqn6XVFPbEkkk26uVXYTPZEM2sXi5v1VSUNlt1ooq28LG2GO4XKoWnZUyZxnl"
        "xsqr6ZMRunhj1FYaWp8mao1JhzJKJ1IjIORyL86SNdjZU6YyXeGOlZdHcSIK3V2lLhRafrKaennZWU/nRwuVuWORW5wuUxn3A6W4"
        "Z8Zr/qu+Xey37R81mrLSsTJ/x0k+Z/RcYTKeuUzscp8T9T1GveI2pLtVKrG0lU63U0aLlIoodv8AiVVVToPhjqTXPxFbc9SafSkp"
        "WW6NtPNzI51YjJFRr5E6sfyKm3Y8vVXhnpNY01ZqTRtyms9fcnLUyW6q/EpZJFX5lRfqZzd0ynsBzSxUVGuc3dVwXlTq1Nkz1QlX"
        "2x3vR14dadQW59BcWN5uR+HMlTpzxvTZzf5kbDudFXHNjoB5lVGqTIi/Mmd+5ZYitnYxN2o7DkXqhJrmq9kbo2q5zVXKFmFr5aiJ"
        "7UTZyLt6ge7TRI+eFkmEjV6OX2anU7W8M9ClFwjtL0iWNauWeoVFTCrzSuwv6oiHFFOxyrVLIjlRI3NRUTO7k5UT+Kn6LaItX7D0"
        "lZLdhqLS0cUS8qYTKNTOwHvgAASYvtoRiTF9tAKwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEaX7ilBXL9xSgAAAAAAs1Kfh"
        "KWE6EmdMxOIrVUDSniyp5argvcaenifLUS1tGyNjEyrnrM1ERP1Nb6A1NaeCtdd66/6npKiSvha2voqCkWSSlqGJ1k5cqiY2yu2T"
        "dnHx1evCy809sljhuVY+Ckp55FwkL5JWMR6L6K3OU9znKz6vkvHBHVFXQUq3HVekZ2Ud1jfyvfcIY358xyonM5iplV/JQLU/HniZ"
        "xXmuEugrZSWaz0sradtfcGrJLUyPXDGMaqY5l64RNk6mH2a8cdtSaj1Fbm66dTUun1VlxuasalLFKnSJqonzPVdsIe3Tat15qmlo"
        "7/pbnrLs2KWnqbNbYmtpbS2Rv4cnm+sy5Re+DEdbw3y6UVo4b6VtV8VtihluFx81qxTV9Yu80zu6MVVRO+dgPSvereL+k6ekWv4q"
        "UzrnK93mUECMnlian05RqdXeiHtaS19xorauZl11hUUTIqdZ3unsqOZCvo2VyojWqv55PSsdlu3AfhtUar1HUW6tqLThbfa6ONE8"
        "+WoREa+edUzIrc5RE6YPH1dWapvPD7SlhtlwhWiuUn7TuV/ralIqSorJHK74Zrl2VI+3sBlNRxT4vWdVhqb3pqeRycySV1umpkTs"
        "1q9HqvoibmXM19xuttuZV1Nq0jdJXxNlZRUk746l/N0arF3auN9zTFjvM2jbM2jr9etu9vvdw+HqKxnO5LXUR7+dDI5MSNxsuOhF"
        "v8VlrnVVTp+9zVWsWuVYLlaa9WefE5fqqpHqiZT2A2JffE3xB01Kxt84XUtM6R6xse+rXlc5E3RHImFwWrf4urw18kt14ewzUMbe"
        "d8lrrUe+NnqqopoXUtNqCRkNun1O+826ics0TJ5l5PPcn4nlZ3f67nkWqrWop6qGhoI6SWCDzZZ0nRsq4Xsv1ov9xAO5dFeJzhfr"
        "CSGCK9OttY9E/BuTFgwv93nX5V/ibjpn0lbGyWnqGTQvRHNe1yPY5PZU2U/J5dLzXFqyxJFOkr/xJUXlZCvqitX+WDMdC6+1fwiq"
        "pK/TV3fJa43YltVcquglT1wn7qr6Km6Afpk+1UnPzeUnunopR5EEOyMREznBrDg1x/09xdo1p4FWg1DA3mqLVO9FkRPV0a/vs903"
        "T1NpvakiZauQIslNBK5FROVfXsVtp42YVjERcdUKvKc1UwhWxnyqrtsbqqr0QChGuc7Oynj6s1rYNAWaa8aiuNPb6GL9+Xdz17Na"
        "m7l9kNW8TfE5prRj5rVp2NdT6ka1yrTULuaGnx1WWRNkROyZU4quHEmp1ZqlupNZ1n7arlikfFTuRfhqN2/JG2Ppj3A7Y09xy1Fx"
        "Gpaq76M0XHV6Wg54lrLrWNpXTyN68ib4THq7B5dq8Qt1rLdRV8fCq8VtBVSrCklsqoqtzFRcLztTdu/TPU5mhotSX6wwQWq6VVBR"
        "10Lairt0Uix0b98q1yJ9KLjdSBp7UOoLXxCr7fcbpJo631Enk101FMsLKJmNnNx9WU6bb5A6z1Dx8uGnJIY3cJNSRz1i8sLql0Ub"
        "JU7K7KojvZTKtA+IHSOqJP2fNLLp+9xbPtV3b8O9q/4XL8rk/JTmjRlrp9f6p/slrJ+q6vTlYs1TZL1XyyRSVEUafW1vRM9UX8jE"
        "LdXWXiDT1rr5S3a5LpxHQMq3TpHTywteqRrKn1eauMcqdQOrfERw/wBTcSabT9bp6O21tNa1kmfSufyzTOcmEWOT6cImflXqpyVJ"
        "5kFXNQ1cFRS10D1Salqo1ZKz80X+qbKbxtmr7twdt0d/tthuP9hqhkTau11svlJDO/o+kV65RF9WLt6oYbxo4oWXifX2WtstsqKR"
        "1BG9tRV1kaMllV2yRbdWp1z/AAAwCdEfGqYxjCopDhTM0beio5Mr+pfjqFWNFdyo9U6nxqNe+BqLhXPRPzAzHSVrdcNS2uiejljr"
        "q2CFF7Jzouf+E/RCJqNY1E9EOKOAtoS78V7a1zmuitcEtW5i+jvob/VVO2kTAAAACTF9tCMSYvtoBWAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAjS/cUoK5fuKUAAAAAAFubeJxEapOVOZFRfUiOgexdkygGE8XNIXPXOgq+z2eeOG4vkgnhfK5WtV0crX8qqm6Z"
        "5cZOS+Kdi1LwjuGoq+1W2ns1Vr1ae3sgtD/ilRc5majVRFa5yKqoqJj+J15xO18zhroi6ahkopayamajKeli+qeVy4Y1P1Xf2yfn"
        "nBc9bXbV9HqOnVs2vamSWthmZKjmUsaoqOdKjvlYjU2b2QDoGuZpXT+mX6d0ZaZLnQX+40ElPa7fI5J5/Jx8S6XdHRLlqbrjdDBl"
        "4yaFl1/ULqBt4o57ZVzUvxNLI5HVULm8jY5nNXKcnRyp9WDS1DHceHtquWraTUddTaqqq6ShppqH7U6dahyyLs5N8Jj1MbluEOk7"
        "xa7np69rXVnktnnfNT7Rzu3fG5rvrTrlfXIHXs1w1FxJ1HcLHcm2Wt4XVtCxlElHh0NO1Ew2Rk3XzGKmVz0PLsVht+sbPaLFT2On"
        "u+gqiatbaaJ1V/3aqpmrmRVTdUk3XHTc1tpG/cNeI1mls11rqjh7qqqeiLVW+RzbbVu9488rM+qbfmZ9cvD3ruz18N6oNYytvEMX"
        "lxTWikSKBYVTHM1EXHMqdV9QKNT3bQFXp3WdXT0VLR+VaqaCyQVEXIkFQiqkzImej+ZN/VTRNxqaauqEqaSGOaeolax8OORsbUTd"
        "VRP13Mvl4R6m058XNV3yuzPIsjl/Zz5WvkXq5yL0X3Q813CmvulMyRt6uj5FVzZlhtrmxp7JjcDy63V1gt1vqLZYLVBFh7ZZbhXq"
        "skyORdooGp9DOuV9TzLdraxQz3JbppClr4KukfBG5kysfBMq5Sdi+ip2M5pvDvW3G3xwMrq5JolzE5loeiLnrzuXcyyzeDl08LXX"
        "PUVdHI5No4aZrV/moHNUklZTshVHrEmOeNWv/mvdVMzd+ztdW+CmgucFpraRiPdR1i8sU7vV6S9/8KnSNr8Flh5OWeousz12R8kz"
        "WY9+Vv8AQ+XHwe8P7NTq+76tkoETdyz1bGoifkqgcvUlvq9JV1PXtubaWogerqavo5vxIpE6Kip1avY6+4D+Kak1w6DT2rXwW3Ui"
        "IjYapF5YK7332Y/26L6GrazhPwBssqrW8T0q4mNVEiinWRzVTty5PHqLF4ZXMWNNTakV3VJIYX4/TLQO1tfcUdM8NbV8fqK5sp+f"
        "aKni/EnnXsxibr+fQ4m4seIfVXFN1VRUU66Z0lC/kkp/NVtRVNX/AHjk33T91NvzPq0Hh3+MgrZdYayqZoVarVljc5cIuUTKp0Mk"
        "rr34aLpX1VfW0t5rqud/myOfFKmVxjCIm2ANRpxQoNNWupo9K2+OKoqYlp1rJ4mt8mNUw5GtT6nLv8zt9zF7KttlShp3UcVUlLVf"
        "EzumnSJKiPCfhd0z3N/rxG8N1ncjqXh/XV7moiN8ym+XHf5nF5nFbw5XNPJruGs1HE7/AMRKRMp+rXZAxyy6o0jdb3aKFLUumtLU"
        "1R8Xd5a6tdO+sYxFVIGImytzjZP1JMnGXRV7u97u130xPDPW3RHNu0ULJ1hpGoiRwtY7ZruVPTpkz6t1v4btTaStmmq2eeisVukW"
        "WmpEpZI3xvXOVWREVy5z6qQ6G1eFCvpvho7m2FObmzPPPGuf1Ay7w9TX/ihf71q6sqaiTTlPVpT21atqeY2BnSJmNkTOObuYTwxt"
        "dl05xK1PBfkZXNj8+rWgWLFFRVySc0MKv6OkVuMdlN06Dt3DCemtdJpDU0FTDa+b4OkhuHK2JzvqdyIqK5y91yYdxP8ADfd36fv3"
        "9gdRV9LNdqltfW2erk5oqyZq5RzJF+Zj9tt8AZBpHTVVxB4w61rdXWt0umaWlpGMttQ/4ij+M5fmVududrdlx0yexqzwv8Or6ivt"
        "sFbYKvPMktukXkz7xuy1TyOFPiM4e0GnaDT14p6vS1ZQO+DnZcWKsfnps5XTbplXZVVdhToingo66COppVimglbzMkjfzNci9FRU"
        "6oBxXqrwwauszZJrFXUuoKZerHIlPU4/y/Sv6YNSTUlVZrvDbbrRVdDWscuYKuJY3Ljtnr+aH6ZramOVF5GpgxvXPC+wcRLOttvt"
        "L5rWLzQ1DF5Zqd/95j+qKBoHwl22prNTapvfk8tFDDHQtlVPqlyrnIn5JjPudaHh6R0latEWKlstmpkp6GmbhqZy5y+rnL6uVd1U"
        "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"
    ),
}


if __name__ == "__main__":
    TebakBrandJungle().run()
