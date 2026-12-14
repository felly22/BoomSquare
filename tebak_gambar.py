"""
==============================================================================
  TEBAK GAMBAR — Ocean Minimalist Edition (Timer 45 Detik • Self-Contained)
  - Desain antarmuka ultra-minimalis & fokus bermain (tanpa tombol Kunci Jawaban,
    tanpa tombol Lewati, dan tanpa petunjuk/clue).
  - Tema lautan dengan efek interaktif:
      * Ikan-ikan berenang yang langsung menjauh saat kursor mendekat.
      * Ubur-ubur melayang yang mengeluarkan efek setrum listrik saat diklik.
  - Semua 6 gambar (2_2.jpg s.d. 7_2.jpg) tertanam langsung di dalam file.
==============================================================================

CARA MENJALANKAN:
1. Pastikan Python 3 dan Pygame sudah terinstal:
       pip install pygame
2. Jalankan langsung:
       python tebak_gambar_game-v5_lautan.py
"""

import array
import base64
import difflib
import io
import math
import random
import sys

import pygame


# ============================================================================
# KONFIGURASI GAME
# ============================================================================
GAME_DURATION = 45.0  # Durasi total permainan (detik)
MAX_LIVES = 3

LEVELS = [
    {
        "id": 1,
        "image": "2_2.jpg",
        "answer": "AIR MATA",
        "accepted": ["AIR MATA", "AIRMATA"],
    },
    {
        "id": 2,
        "image": "3_2.jpg",
        "answer": "MATAHARI",
        "accepted": ["MATAHARI", "MATA HARI"],
    },
    {
        "id": 3,
        "image": "4_2.jpg",
        "answer": "BUNGA TIDUR",
        "accepted": ["BUNGA TIDUR", "BUNGATIDUR"],
    },
    {
        "id": 4,
        "image": "5_2.jpg",
        "answer": "BUAH HATI",
        "accepted": ["BUAH HATI", "BUAHHATI"],
    },
    {
        "id": 5,
        "image": "6_2.jpg",
        "answer": "BUAH TANGAN",
        "accepted": ["BUAH TANGAN", "BUAHTANGAN"],
    },
    {
        "id": 6,
        "image": "7_2.jpg",
        "answer": "PERAHU KERTAS",
        "accepted": ["PERAHU KERTAS", "PERAHUKERTAS"],
    },
]


# ============================================================================
# PALET WARNA & KONSTANTA TAMPILAN (Ocean Minimalist Theme)
# ============================================================================
WIDTH, HEIGHT = 800, 660
FPS = 60
TITLE = "Tebak Gambar — Ocean Minimalist"

WHITE = (255, 255, 255)
GRAY = (180, 180, 180)

OCEAN_THEME = {
    "background": (232, 246, 253),
    "background_deep": (205, 234, 248),
    "empty": (206, 236, 249),
    "text": (15, 56, 84),
}

BG = OCEAN_THEME["background"]
SURFACE = WHITE
SURFACE_SUBTLE = OCEAN_THEME["empty"]
BORDER = (176, 222, 242)
BORDER_FOCUS = (14, 116, 168)

TEXT_PRIMARY = OCEAN_THEME["text"]
TEXT_SECONDARY = (58, 114, 146)
TEXT_LIGHT = GRAY

ACCENT = (2, 132, 199)
ACCENT_HOVER = (3, 105, 161)
SUCCESS = (16, 163, 114)
SUCCESS_SOFT = (232, 249, 242)
WARNING = (217, 119, 6)
WARNING_SOFT = (254, 243, 199)
DANGER = (220, 53, 69)
DANGER_SOFT = (254, 226, 226)

# Palet warna biota laut (ikan & ubur-ubur) di latar belakang
FISH_PALETTE = [
    ((255, 138, 91), (255, 214, 165)),   # Clownfish Coral
    ((56, 189, 248), (186, 230, 253)),   # Sky Tang
    ((251, 191, 36), (254, 243, 199)),   # Golden Butterflyfish
    ((45, 212, 191), (153, 246, 228)),   # Seafoam Damselfish
    ((244, 114, 182), (251, 207, 232)),  # Reef Anthias
    ((99, 179, 237), (219, 234, 254)),   # Sapphire Chromis
]

JELLY_PALETTE = [
    (125, 211, 252),  # Aqua Jelly
    (165, 180, 252),  # Bioluminescent Periwinkle
    (103, 232, 249),  # Cyan Medusa
    (240, 171, 252),  # Soft Sea-Orchid
]


# ============================================================================
# AUDIO PROSEDURAL RINGAN (Tanpa file suara eksternal)
# ============================================================================
class SoundFX:
    """Efek suara minimalis yang dibangkitkan langsung di memori."""

    def __init__(self):
        self.enabled = False
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.enabled = True
            self.sounds["click"] = self._make_tone([(620.0, 0.035)], volume=0.12)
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
            self.sounds["shock"] = self._make_shock_sound(volume=0.18)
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

    def _make_shock_sound(self, volume=0.18):
        sample_rate = 22050
        dur = 0.24
        n_samples = int(sample_rate * dur)
        samples = array.array("h")
        rng = random.Random(42)
        for i in range(n_samples):
            t = i / sample_rate
            env = min(1.0, i / 80.0) * ((1.0 - i / n_samples) ** 1.4)
            buzz = 1.0 if math.sin(2.0 * math.pi * (145.0 + 90.0 * math.sin(90.0 * t)) * t) >= 0 else -1.0
            crackle = rng.uniform(-0.65, 0.65) if (i % 19 < 6) else 0.0
            val = max(-1.0, min(1.0, 0.65 * buzz + crackle))
            samples.append(int(val * env * volume * 32767))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name):
        if self.enabled and name in self.sounds:
            try:
                self.sounds[name].play()
            except Exception:
                pass


# ============================================================================
# EFEK LAUT INTERAKTIF: GELEMBUNG AIR, IKAN MENJAUH & UBUR-UBUR SETRUM
# ============================================================================
class OceanBubble:
    """Gelembung udara halus yang naik perlahan di latar belakang laut."""

    def __init__(self, initial_spread=True, x=None, y=None, radius=None):
        self.reset(initial_spread=initial_spread, x=x, y=y, radius=radius)

    def reset(self, initial_spread=False, x=None, y=None, radius=None):
        self.x = x if x is not None else random.uniform(20, WIDTH - 20)
        if y is not None:
            self.y = y
        elif initial_spread:
            self.y = random.uniform(0, HEIGHT)
        else:
            self.y = random.uniform(HEIGHT + 10, HEIGHT + 70)
        self.radius = radius if radius is not None else random.randint(3, 8)
        self.vy = random.uniform(22.0, 56.0)
        self.sway_amp = random.uniform(4.0, 14.0)
        self.sway_freq = random.uniform(1.2, 2.6)
        self.phase = random.uniform(0, 2 * math.pi)
        self.t = random.uniform(0, 10.0)

    def update(self, dt):
        self.t += dt
        self.y -= self.vy * dt
        if self.y < -20:
            self.reset(initial_spread=False)

    def draw(self, surface):
        dx = self.x + math.sin(self.t * self.sway_freq + self.phase) * self.sway_amp
        r = self.radius
        bub = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
        cx, cy = r + 2, r + 2
        pygame.draw.circle(bub, (255, 255, 255, 65), (cx, cy), r)
        pygame.draw.circle(bub, (255, 255, 255, 145), (cx, cy), r, width=1)
        if r >= 4:
            pygame.draw.circle(bub, (255, 255, 255, 190), (cx - r // 3, cy - r // 3), max(1, r // 3))
        surface.blit(bub, (int(dx - cx), int(self.y - cy)))


class OceanFish:
    """Ikan-ikan laut yang berenang santai dan langsung menjauh saat kursor mendekat."""

    FLEE_RADIUS = 145.0

    def __init__(self):
        self.body_color, self.accent_color = random.choice(FISH_PALETTE)
        self.size = random.randint(15, 24)
        self.x = random.uniform(40, WIDTH - 40)
        self.y = random.uniform(55, HEIGHT - 55)
        direction = random.choice([-1, 1])
        self.base_speed = random.uniform(42.0, 78.0)
        self.vx = direction * self.base_speed
        self.vy = random.uniform(-10.0, 10.0)
        self.swim_phase = random.uniform(0, 2 * math.pi)
        self.wave_freq = random.uniform(1.5, 2.8)
        self.flee_timer = 0.0
        self.facing = direction  # 1 = kanan, -1 = kiri

    def update(self, dt, mouse_pos, bubbles_list):
        mx, my = mouse_pos
        dx = self.x - mx
        dy = self.y - my
        dist = math.hypot(dx, dy)

        if dist < self.FLEE_RADIUS:
            # Kursor mendekat: ikan terkejut dan berenang menjauh dengan cepat!
            if dist < 1e-3:
                ang = random.uniform(0, 2 * math.pi)
                nx, ny = math.cos(ang), math.sin(ang)
            else:
                nx, ny = dx / dist, dy / dist

            panic_factor = 1.0 - (dist / self.FLEE_RADIUS)
            flee_speed = 210.0 + panic_factor * 155.0
            target_vx = nx * flee_speed
            target_vy = ny * flee_speed

            was_calm = self.flee_timer <= 0.05
            self.flee_timer = 0.65
            steer = min(1.0, dt * 12.0)
            self.vx += (target_vx - self.vx) * steer
            self.vy += (target_vy - self.vy) * steer

            if was_calm and len(bubbles_list) < 42:
                bubbles_list.append(
                    OceanBubble(initial_spread=False, x=self.x, y=self.y, radius=random.randint(2, 4))
                )
        else:
            if self.flee_timer > 0.0:
                self.flee_timer = max(0.0, self.flee_timer - dt)

            # Kembali berenang santai mengikuti arus
            if abs(self.vx) > 5.0:
                self.facing = 1 if self.vx >= 0 else -1
            cruising_vx = self.facing * self.base_speed
            cruising_vy = math.sin(self.swim_phase * 0.45) * 16.0
            relax = min(1.0, dt * 3.2)
            self.vx += (cruising_vx - self.vx) * relax
            self.vy += (cruising_vy - self.vy) * relax

        if abs(self.vx) > 4.0:
            self.facing = 1 if self.vx >= 0 else -1

        speed_now = math.hypot(self.vx, self.vy)
        self.swim_phase += dt * (6.5 + speed_now * 0.08)

        self.x += self.vx * dt
        self.y += self.vy * dt

        # Bungkus posisi horizontal agar ikan terus mengalir alami di lautan
        margin_x = self.size * 2.2
        if self.x < -margin_x:
            self.x = WIDTH + margin_x
        elif self.x > WIDTH + margin_x:
            self.x = -margin_x

        # Pantulan lembut di batas atas & bawah layar
        margin_y = 36
        if self.y < margin_y:
            self.y = margin_y
            self.vy = abs(self.vy) * 0.6
        elif self.y > HEIGHT - margin_y:
            self.y = HEIGHT - margin_y
            self.vy = -abs(self.vy) * 0.6

    def draw(self, surface):
        s = self.size
        w = int(s * 3.2)
        h = int(s * 2.2)
        fish_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = int(w * 0.54), h // 2

        alpha = 185 if self.flee_timer > 0 else 155
        body_col = (*self.body_color, alpha)
        fin_col = (*self.accent_color, min(225, alpha + 25))
        stripe_col = (255, 255, 255, min(170, alpha))

        tail_wag = math.sin(self.swim_phase) * (s * 0.26)
        body_rx = int(s * 0.78)
        body_ry = int(s * 0.46)

        # Ekor ikan bergoyang
        tail_base_x = cx - body_rx + 3
        tail_tip_x = tail_base_x - int(s * 0.62)
        tail_pts = [
            (tail_base_x, cy),
            (tail_tip_x, int(cy - s * 0.42 + tail_wag)),
            (tail_tip_x + int(s * 0.14), int(cy + tail_wag * 0.5)),
            (tail_tip_x, int(cy + s * 0.42 + tail_wag)),
        ]
        pygame.draw.polygon(fish_surf, fin_col, tail_pts)

        # Sirip punggung & sirip perut
        dorsal_pts = [
            (cx - int(s * 0.25), cy - body_ry + 2),
            (cx - int(s * 0.05), cy - body_ry - int(s * 0.30)),
            (cx + int(s * 0.24), cy - body_ry + 2),
        ]
        pygame.draw.polygon(fish_surf, fin_col, dorsal_pts)

        pelvic_pts = [
            (cx - int(s * 0.12), cy + body_ry - 2),
            (cx - int(s * 0.26), cy + body_ry + int(s * 0.24)),
            (cx + int(s * 0.10), cy + body_ry - 2),
        ]
        pygame.draw.polygon(fish_surf, fin_col, pelvic_pts)

        # Badan ikan
        body_rect = pygame.Rect(cx - body_rx, cy - body_ry, body_rx * 2, body_ry * 2)
        pygame.draw.ellipse(fish_surf, body_col, body_rect)

        # Garis hias & kilau lembut
        stripe_rect = pygame.Rect(cx - int(s * 0.16), cy - body_ry + 2, max(3, int(s * 0.18)), body_ry * 2 - 4)
        pygame.draw.ellipse(fish_surf, stripe_col, stripe_rect)

        # Sirip samping
        pectoral_pts = [
            (cx + int(s * 0.05), cy + 2),
            (cx - int(s * 0.22), cy + int(s * 0.22) + int(tail_wag * 0.25)),
            (cx - int(s * 0.14), cy - 2),
        ]
        pygame.draw.polygon(fish_surf, fin_col, pectoral_pts)

        # Mata ikan (sedikit membesar saat kaget menjauh)
        eye_x = cx + int(body_rx * 0.52)
        eye_y = cy - int(body_ry * 0.16)
        eye_r = max(3, int(s * (0.17 if self.flee_timer > 0 else 0.14)))
        pygame.draw.circle(fish_surf, (255, 255, 255, 230), (eye_x, eye_y), eye_r)
        pygame.draw.circle(fish_surf, (15, 35, 55, 240), (eye_x + 1, eye_y), max(1, eye_r // 2))

        if self.facing < 0:
            fish_surf = pygame.transform.flip(fish_surf, True, False)

        # Kemiringan halus sesuai arah gerak vertikal
        pitch = max(-26.0, min(26.0, -math.degrees(math.atan2(self.vy, abs(self.vx) + 45.0)) * 0.55))
        if self.facing < 0:
            pitch = -pitch
        rotated = pygame.transform.rotate(fish_surf, pitch)
        surface.blit(rotated, rotated.get_rect(center=(int(self.x), int(self.y))))


class ElectricSpark:
    """Percikan listrik saat ubur-ubur mengeluarkan setrum."""

    def __init__(self, x, y):
        ang = random.uniform(0, 2 * math.pi)
        spd = random.uniform(70.0, 220.0)
        self.x = x
        self.y = y
        self.vx = math.cos(ang) * spd
        self.vy = math.sin(ang) * spd
        self.life = random.uniform(0.18, 0.42)
        self.max_life = self.life
        self.size = random.randint(2, 4)

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.92
        self.vy *= 0.92
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int(255 * (self.life / self.max_life))))
        col = (220, 252, 255, alpha) if random.random() < 0.5 else (56, 225, 255, alpha)
        s = pygame.Surface((self.size * 2 + 2, self.size * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(s, col, (self.size + 1, self.size + 1), self.size)
        surface.blit(s, (int(self.x - self.size - 1), int(self.y - self.size - 1)))


class ElectricJellyfish:
    """Ubur-ubur melayang yang mengeluarkan setrum listrik saat diklik."""

    def __init__(self, x=None, y=None):
        self.color = random.choice(JELLY_PALETTE)
        self.size = random.randint(22, 29)
        self.x = x if x is not None else random.uniform(55, WIDTH - 55)
        self.y = y if y is not None else random.uniform(95, HEIGHT - 95)
        self.base_x = self.x
        self.vy = random.uniform(-16.0, -8.0)
        self.sway_amp = random.uniform(14.0, 28.0)
        self.sway_freq = random.uniform(0.8, 1.4)
        self.phase = random.uniform(0, 2 * math.pi)
        self.shock_timer = 0.0
        self.shock_duration = 0.75
        self.arc_refresh_timer = 0.0
        self.bolts = []

    def is_clicked(self, pos):
        mx, my = pos
        hit_r = self.size * 1.45
        return math.hypot(mx - self.x, my - (self.y + self.size * 0.25)) <= hit_r

    def trigger_shock(self, sparks_list):
        self.shock_timer = self.shock_duration
        self.arc_refresh_timer = 0.0
        self._build_lightning_bolts()
        for _ in range(18):
            sparks_list.append(
                ElectricSpark(
                    self.x + random.uniform(-self.size * 0.5, self.size * 0.5),
                    self.y + random.uniform(-self.size * 0.3, self.size * 0.6),
                )
            )

    def _build_lightning_bolts(self):
        self.bolts = []
        num_bolts = random.randint(6, 9)
        for i in range(num_bolts):
            base_ang = (2 * math.pi * i / num_bolts) + random.uniform(-0.35, 0.35)
            start_r = self.size * random.uniform(0.45, 0.75)
            length = self.size * random.uniform(1.35, 2.35)
            steps = random.randint(4, 6)
            pts = []
            for st in range(steps + 1):
                frac = st / steps
                cur_r = start_r + length * frac
                jitter = random.uniform(-9.0, 9.0) * (0.4 + frac)
                perp_ang = base_ang + math.pi / 2
                px = self.x + math.cos(base_ang) * cur_r + math.cos(perp_ang) * jitter
                py = self.y + math.sin(base_ang) * cur_r + math.sin(perp_ang) * jitter
                pts.append((int(px), int(py)))
            self.bolts.append(pts)

    def update(self, dt):
        self.phase += dt * 3.1
        pulse_boost = max(0.0, math.sin(self.phase)) * 12.0
        self.y += (self.vy - pulse_boost) * dt
        self.x = self.base_x + math.sin(self.phase * self.sway_freq) * self.sway_amp

        if self.y < -65:
            self.y = HEIGHT + 65
            self.base_x = random.uniform(55, WIDTH - 55)

        if self.shock_timer > 0.0:
            self.shock_timer = max(0.0, self.shock_timer - dt)
            self.arc_refresh_timer -= dt
            if self.arc_refresh_timer <= 0.0:
                self.arc_refresh_timer = 0.055
                self._build_lightning_bolts()

    def draw(self, surface):
        s = self.size
        pulse = math.sin(self.phase)
        bell_rx = int(s * (0.95 - 0.12 * pulse))
        bell_ry = int(s * (0.76 + 0.12 * pulse))

        is_shocking = self.shock_timer > 0.0
        shock_ratio = (self.shock_timer / self.shock_duration) if is_shocking else 0.0

        pad = int(s * 2.6)
        w = pad * 2
        h = pad * 2 + int(s * 1.2)
        jsurf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = pad, pad

        # Efek gelombang setrum melingkar saat diklik
        if is_shocking:
            wave_r = int(s * (1.1 + (1.0 - shock_ratio) * 1.9))
            wave_alpha = max(0, min(210, int(210 * shock_ratio)))
            pygame.draw.circle(jsurf, (56, 232, 255, wave_alpha), (cx, cy), wave_r, width=2)
            glow_r = int(s * 1.35)
            pygame.draw.circle(jsurf, (125, 249, 255, int(75 * shock_ratio)), (cx, cy), glow_r)

        # Tentakel bergelombang di bawah payung ubur-ubur
        tentacle_offsets = [-0.58, -0.28, 0.0, 0.28, 0.58]
        for idx, off in enumerate(tentacle_offsets):
            tx0 = cx + int(bell_rx * off)
            ty0 = cy + int(bell_ry * 0.15)
            t_len = int(s * (1.25 if idx % 2 == 0 else 1.0))
            t_pts = []
            segs = 6
            for k in range(segs + 1):
                f = k / segs
                wobble = math.sin(self.phase * 1.5 - f * 3.4 + idx) * (4.5 * f)
                if is_shocking:
                    wobble += random.uniform(-3.5, 3.5) * f
                t_pts.append((int(tx0 + wobble), int(ty0 + t_len * f)))
            t_col = (224, 252, 255, 235) if is_shocking else (*self.color, 155)
            pygame.draw.lines(jsurf, t_col, False, t_pts, width=2)

        # Payung (bell) ubur-ubur setengah kubah
        bell_rect = pygame.Rect(cx - bell_rx, cy - bell_ry, bell_rx * 2, bell_ry * 2)
        dome_pts = []
        steps = 18
        for k in range(steps + 1):
            ang = math.pi + (math.pi * k / steps)
            px = cx + math.cos(ang) * bell_rx
            py = cy + math.sin(ang) * bell_ry + int(bell_ry * 0.18)
            dome_pts.append((int(px), int(py)))
        # Gelombang lembut di tepi bawah payung
        scallops = 6
        for k in range(scallops, -1, -1):
            frac = k / scallops
            px = cx - bell_rx + (2 * bell_rx * frac)
            py = cy + int(bell_ry * 0.18) + int(math.sin(frac * math.pi * 3 + self.phase) * 2.5)
            dome_pts.append((int(px), int(py)))

        if is_shocking:
            fill_col = (186, 250, 255, 225)
            rim_col = (255, 255, 220, 250)
        else:
            fill_col = (*self.color, 145)
            rim_col = (255, 255, 255, 195)

        pygame.draw.polygon(jsurf, fill_col, dome_pts)
        pygame.draw.polygon(jsurf, rim_col, dome_pts, width=2)

        # Kilau lembut di dalam payung
        shine_rect = pygame.Rect(cx - int(bell_rx * 0.45), cy - int(bell_ry * 0.62), int(bell_rx * 0.55), int(bell_ry * 0.35))
        pygame.draw.ellipse(jsurf, (255, 255, 255, 165), shine_rect)

        surface.blit(jsurf, (int(self.x - cx), int(self.y - cy)))

        # Sambaran petir / setrum listrik saat ubur-ubur diklik
        if is_shocking:
            bolt_alpha = max(0, min(255, int(255 * min(1.0, shock_ratio * 1.4))))
            bolt_layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            for pts in self.bolts:
                if len(pts) >= 2:
                    pygame.draw.lines(bolt_layer, (34, 211, 238, bolt_alpha), False, pts, width=3)
                    pygame.draw.lines(bolt_layer, (255, 255, 235, bolt_alpha), False, pts, width=1)
            surface.blit(bolt_layer, (0, 0))


# ============================================================================
# EFEK PARTIKEL CONFETTI SAAT JAWABAN BENAR
# ============================================================================
class Particle:
    def __init__(self, x, y):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2.0, 6.5)
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - random.uniform(1.0, 3.5)
        self.gravity = 0.18
        self.size = random.randint(4, 7)
        self.life = random.randint(30, 58)
        self.max_life = self.life
        self.color = random.choice([SUCCESS, ACCENT, WARNING, (56, 189, 248), (45, 212, 191)])

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.vx *= 0.98
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int(230 * (self.life / self.max_life))))
        dot = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.circle(dot, (*self.color, alpha), (self.size // 2, self.size // 2), self.size // 2)
        surface.blit(dot, (int(self.x), int(self.y)))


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
    return " ".join(text.strip().upper().split())


def load_embedded_image(filename, max_w, max_h):
    b64_data = EMBEDDED_IMAGES.get(filename)
    if not b64_data:
        return None, False
    raw_bytes = base64.b64decode(b64_data)
    img_stream = io.BytesIO(raw_bytes)
    img = pygame.image.load(img_stream, filename).convert()
    iw, ih = img.get_size()
    scale = min(max_w / iw, max_h / ih)
    new_size = (max(1, int(iw * scale)), max(1, int(ih * scale)))
    return pygame.transform.smoothscale(img, new_size), True


# ============================================================================
# ENGINE UTAMA GAME TEBAK GAMBAR — OCEAN MINIMALIST EDITION
# ============================================================================
class TebakGambarLautan:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.sfx = SoundFX()

        # Tipografi bersih & modern
        self.font_title = pygame.font.SysFont("segoeui,helvetica,arial,dejavusans", 44, bold=True)
        self.font_h1 = pygame.font.SysFont("segoeui,helvetica,arial,dejavusans", 36, bold=True)
        self.font_h2 = pygame.font.SysFont("segoeui,helvetica,arial,dejavusans", 24, bold=True)
        self.font_h3 = pygame.font.SysFont("segoeui,helvetica,arial,dejavusans", 17, bold=True)
        self.font_body = pygame.font.SysFont("segoeui,helvetica,arial,dejavusans", 15)
        self.font_small = pygame.font.SysFont("segoeui,helvetica,arial,dejavusans", 13)
        self.font_timer = pygame.font.SysFont("consolas,segoeui,arial,dejavusans", 20, bold=True)
        self.font_input = pygame.font.SysFont("consolas,segoeui,arial,dejavusans", 21, bold=True)

        # Frame gambar persegi minimalis tepat di tengah
        self.image_box = pygame.Rect((WIDTH - 356) // 2, 96, 356, 356)
        self.loaded_images = {}
        for lvl in LEVELS:
            surf, ok = load_embedded_image(lvl["image"], self.image_box.w - 20, self.image_box.h - 20)
            self.loaded_images[lvl["id"]] = (surf, ok)

        # Latar laut bergradasi halus & elemen laut interaktif
        self.bg_surface = self._build_ocean_gradient()
        self.bubbles = [OceanBubble(initial_spread=True) for _ in range(22)]
        self.fishes = [OceanFish() for _ in range(14)]
        jelly_positions = [
            (92, 165),
            (708, 195),
            (84, 430),
            (716, 445),
            (155, 575),
        ]
        self.jellyfishes = [ElectricJellyfish(x=jx, y=jy) for jx, jy in jelly_positions]
        self.electric_sparks = []

        self.active_levels = list(LEVELS)
        self._last_first_id = None
        self.state = "MENU"  # MENU, PLAYING, LEVEL_CLEAR, VICTORY, GAME_OVER
        self.reset_game()
        self._build_buttons()

        pygame.key.set_repeat(340, 40)

    def _build_ocean_gradient(self):
        surf = pygame.Surface((WIDTH, HEIGHT))
        top_col = OCEAN_THEME["background"]
        bot_col = OCEAN_THEME["background_deep"]
        for y in range(HEIGHT):
            t = y / max(1, HEIGHT - 1)
            r = int(top_col[0] + (bot_col[0] - top_col[0]) * t)
            g = int(top_col[1] + (bot_col[1] - top_col[1]) * t)
            b = int(top_col[2] + (bot_col[2] - top_col[2]) * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (WIDTH, y))
        return surf

    def _build_buttons(self):
        # Menu Utama — 1 tombol aksi utama yang bersih (tanpa Kunci Jawaban)
        self.btn_start = MinimalButton(
            (WIDTH // 2 - 125, 352, 250, 52),
            "Mulai Bermain",
            bg=ACCENT,
            hover_bg=ACCENT_HOVER,
            text_color=WHITE,
            border_color=None,
            font=self.font_h3,
            radius=14,
        )

        # Layar Bermain — input + tombol Jawab, serta tombol Menu kecil (tanpa Lewati)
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

        # Modal Level Selesai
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

        # Layar Akhir (Selesai / Game Over)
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
        self.ui_time = 0.0

    @property
    def current_level(self):
        return self.active_levels[self.level_idx]

    def spawn_confetti(self, cx, cy, count=36):
        for _ in range(count):
            self.particles.append(Particle(cx, cy))

    def set_feedback(self, msg, color, duration=2.4):
        self.feedback_msg = msg
        self.feedback_color = color
        self.feedback_timer = duration

    def check_answer(self):
        guess = normalize_text(self.user_input)
        if not guess:
            self.set_feedback("Ketik jawabanmu terlebih dahulu.", WARNING, 1.8)
            return

        lvl = self.current_level
        accepted = [normalize_text(a) for a in lvl["accepted"]]
        main_ans = normalize_text(lvl["answer"])
        if main_ans not in accepted:
            accepted.append(main_ans)

        if guess in accepted:
            speed_bonus = max(0, int(40 - self.level_elapsed * 2.5))
            streak_bonus = self.streak * 15
            earned = 100 + speed_bonus + streak_bonus
            self.score += earned
            self.last_earned_points = earned
            self.streak += 1
            self.solved_count += 1
            self.sfx.play("correct")
            self.spawn_confetti(WIDTH // 2, self.image_box.centery, count=42)
            self.state = "LEVEL_CLEAR"
        else:
            close = difflib.get_close_matches(guess, accepted, n=1, cutoff=0.72)
            self.lives -= 1
            self.streak = 0
            self.shake_timer = 0.28
            self.sfx.play("wrong")

            if self.lives <= 0:
                self.game_over_reason = "Nyawa habis"
                self.state = "GAME_OVER"
            elif close:
                self.set_feedback("Hampir benar — periksa ejaan atau spasi.", WARNING, 2.5)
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
            self.state = "VICTORY"

    def _handle_jellyfish_click(self, pos):
        shocked_any = False
        for jelly in self.jellyfishes:
            if jelly.is_clicked(pos):
                jelly.trigger_shock(self.electric_sparks)
                shocked_any = True
        if shocked_any:
            self.sfx.play("shock")
        return shocked_any

    # ------------------------------------------------------------------------
    # INPUT HANDLING
    # ------------------------------------------------------------------------
    def handle_events(self):
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if self.state == "MENU":
                if self.btn_start.is_clicked(event) or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN
                ):
                    self.sfx.play("click")
                    self.reset_game()
                    self.state = "PLAYING"
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self._handle_jellyfish_click(event.pos)

            elif self.state == "PLAYING":
                if self.btn_submit.is_clicked(event):
                    self.check_answer()
                elif self.btn_back_menu.is_clicked(event):
                    self.sfx.play("click")
                    self.state = "MENU"
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self._handle_jellyfish_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        self.check_answer()
                    elif event.key == pygame.K_BACKSPACE:
                        self.user_input = self.user_input[:-1]
                    elif event.key == pygame.K_ESCAPE:
                        self.sfx.play("click")
                        self.state = "MENU"
                    elif len(self.user_input) < 26 and (event.unicode.isalnum() or event.unicode == " "):
                        self.user_input += event.unicode.upper()

            elif self.state == "LEVEL_CLEAR":
                if self.btn_next.is_clicked(event) or (
                    event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE)
                ):
                    self.sfx.play("click")
                    self.advance_level()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self._handle_jellyfish_click(event.pos)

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
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self._handle_jellyfish_click(event.pos)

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
    # UPDATE LOOP (ANIMASI LAUT INTERAKTIF & COUNTDOWN TIMER 45 DETIK)
    # ------------------------------------------------------------------------
    def update(self, dt):
        self.ui_time += dt
        mouse_pos = pygame.mouse.get_pos()

        for bub in self.bubbles:
            bub.update(dt)
        if len(self.bubbles) > 22:
            self.bubbles = [b for b in self.bubbles if b.y >= -18]

        for fish in self.fishes:
            fish.update(dt, mouse_pos, self.bubbles)

        for jelly in self.jellyfishes:
            jelly.update(dt)

        for sp in self.electric_sparks:
            sp.update(dt)
        self.electric_sparks = [sp for sp in self.electric_sparks if sp.life > 0]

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
                self.state = "GAME_OVER"

        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]

    # ------------------------------------------------------------------------
    # RENDERING MINIMALIS
    # ------------------------------------------------------------------------
    def draw_ocean_background(self):
        self.screen.blit(self.bg_surface, (0, 0))
        for bub in self.bubbles:
            bub.draw(self.screen)
        for fish in self.fishes:
            fish.draw(self.screen)
        for jelly in self.jellyfishes:
            jelly.draw(self.screen)
        for sp in self.electric_sparks:
            sp.draw(self.screen)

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
        # Pill info minimalis
        tag = pygame.Rect(WIDTH // 2 - 110, 174, 220, 30)
        pygame.draw.rect(self.screen, SURFACE, tag, border_radius=15)
        pygame.draw.rect(self.screen, BORDER, tag, width=1, border_radius=15)
        tag_txt = self.font_small.render("6 LEVEL  •  45 DETIK", True, TEXT_SECONDARY)
        self.screen.blit(tag_txt, tag_txt.get_rect(center=tag.center))

        # Judul utama
        title = self.font_title.render("Tebak Gambar", True, TEXT_PRIMARY)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 244)))

        sub = self.font_body.render(
            "Selesaikan 6 gambar sebelum waktu 45 detik berakhir.", True, TEXT_SECONDARY
        )
        self.screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 290)))

        # Garis aksen tipis
        pygame.draw.line(self.screen, BORDER, (WIDTH // 2 - 56, 322), (WIDTH // 2 + 56, 322), 1)

        # Satu tombol aksi utama yang bersih
        self.btn_start.draw(self.screen, self.font_h3)

        foot = self.font_small.render(
            "Enter: Mulai / Jawab   •   Esc: Menu", True, TEXT_SECONDARY
        )
        self.screen.blit(foot, foot.get_rect(center=(WIDTH // 2, HEIGHT - 40)))

    def draw_playing(self):
        shake_x = random.randint(-5, 5) if self.shake_timer > 0 else 0

        # 1. Garis progres timer tipis di tepi atas
        ratio = max(0.0, min(1.0, self.time_remaining / GAME_DURATION))
        bar_col = DANGER if self.time_remaining <= 5 else (WARNING if self.time_remaining <= 15 else ACCENT)
        pygame.draw.rect(self.screen, SURFACE_SUBTLE, (0, 0, WIDTH, 4))
        pygame.draw.rect(self.screen, bar_col, (0, 0, int(WIDTH * ratio), 4))

        # 2. Header HUD Minimalis (1 baris bersih)
        lvl = self.current_level
        lvl_txt = self.font_h3.render(f"{self.level_idx + 1:02d} / {len(self.active_levels):02d}", True, TEXT_PRIMARY)
        self.screen.blit(lvl_txt, (36, 30))

        for idx in range(len(self.active_levels)):
            dx = 108 + idx * 14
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

        # 3. Bingkai Gambar Persegi Minimalis
        frame = self.image_box.move(shake_x, 0)
        pygame.draw.rect(self.screen, SURFACE, frame, border_radius=18)
        pygame.draw.rect(self.screen, BORDER, frame, width=1, border_radius=18)

        img_surf, ok = self.loaded_images[lvl["id"]]
        if ok and img_surf is not None:
            self.screen.blit(img_surf, img_surf.get_rect(center=frame.center))

        # 4. Kotak Input + Tombol Jawab Sejajar
        input_rect = pygame.Rect(170 + shake_x, 476, 336, 48)
        pygame.draw.rect(self.screen, SURFACE, input_rect, border_radius=12)
        border_col = DANGER if self.shake_timer > 0 else BORDER_FOCUS
        pygame.draw.rect(self.screen, border_col, input_rect, width=2 if self.shake_timer > 0 else 1, border_radius=12)

        cursor = "|" if int(self.ui_time * 2.4) % 2 == 0 else ""
        if self.user_input:
            inp_surf = self.font_input.render(self.user_input + cursor, True, TEXT_PRIMARY)
            self.screen.blit(inp_surf, inp_surf.get_rect(midleft=(input_rect.x + 16, input_rect.centery)))
        else:
            ph = self.font_body.render("Ketik jawaban..." + cursor, True, TEXT_LIGHT)
            self.screen.blit(ph, ph.get_rect(midleft=(input_rect.x + 16, input_rect.centery)))

        self.btn_submit.draw(self.screen, self.font_h3)

        # 5. Tombol Menu Minimalis (tanpa tombol Lewati)
        self.btn_back_menu.draw(self.screen, self.font_small)

        # 6. Feedback singkat di bawah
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
        # Kartu hasil minimalis terpusat (tanpa daftar Kunci Jawaban)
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
            f"Terjawab  •  {self.solved_count} dari {len(self.active_levels)} level", True, TEXT_PRIMARY
        )
        self.screen.blit(stat_1, stat_1.get_rect(center=(WIDTH // 2, 350)))

        stat_2 = self.font_body.render(time_label, True, TEXT_SECONDARY)
        self.screen.blit(stat_2, stat_2.get_rect(center=(WIDTH // 2, 384)))

        self.btn_restart.draw(self.screen, self.font_h3)
        self.btn_end_menu.draw(self.screen, self.font_h3)

    def draw(self):
        self.draw_ocean_background()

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
                subtitle_text="Semua gambar berhasil ditebak",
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

        pygame.display.flip()

    def run(self):
        while True:
            dt = min(0.1, self.clock.tick(FPS) / 1000.0)
            self.handle_events()
            self.update(dt)
            self.draw()


# ============================================================================
# DATA 6 GAMBAR TERTANAM (2_2.jpg HINGGA 7_2.jpg)
# ============================================================================
EMBEDDED_IMAGES = {
    "2_2.jpg": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAMCAgMCAgMDAwMEAwMEBQgFBQQEBQoHBwYIDAoMDAsKCwsNDhIQDQ4RDgsLEBYQERMU"
        "FRUVDA8XGBYUGBIUFRT/2wBDAQMEBAUEBQkFBQkUDQsNFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQU"
        "FBQUFBQUFBT/wAARCALQAtADASIAAhEBAxEB/8QAHgABAAIBBQEBAAAAAAAAAAAAAAYHAQMEBQgJAgr/xABZEAEAAQMDAAUGBwcQ"
        "BwUJAAAAAQIDBAUGEQcSITFBCBNRYXGBCRQiMpGhsRUjQlJXwdMYGTY4YnJ1doKSlZaztNHhJDM0Q2Oi8BdGc4OyFiUoNTdHZMTS"
        "/8QAHAEBAAIDAQEBAAAAAAAAAAAAAAUGAwQHAgEI/8QAMxEBAAIBAgQDBQgCAwEAAAAAAAECAwQRBRIhMRNBYQYUIlFxMoGRobHB"
        "0fBC4RUjJDP/2gAMAwEAAhEDEQA/APVMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcLuXc+Ptqzj13/lT"
        "euxbimJ7ePwqvZEOZpqiumKqZ5ie2Jh7mlorF5jpLFXLS17Y4nrG2/3sgPDKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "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"
        "MVc2rXP4sRVMfjKFr8qrpmuZvxqelHc/nueeKcyIt/zIp6vu4Q+TiunpbaN5S+Phee8bztD3DHlJ0Q/CWdJOy86xj70t4++tF5im"
        "5c81Ri6hbp9NFdERbrn1V0xz+ND0m6Jel/a3Tbs/G3LtPUqNR067PUuUzHUvY92IiarV2ie2iuOe2J9MTEzExLd0+rxamP8Arnr8"
        "mlqNLl03/wBI6fNNQG41GllW/O2K6fUp3pJ0qLmNcnq89kxK5pjmFfb/AMPr417sBzfRpqtWsbH0i/XV1rlNmLNc/uqJmief5qTq"
        "16DMrrbf1LEnvxs2riPRFVNNX28rKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABpZWRbxce5eu1RRbt0zVVVPhEd6hNf1i5r2rZGbc5"
        "iK54opn8GiO6PoWJ0qa5OJptrTrdXFzJnrXOPxI8PfP2Kq547+xbeD6blpOe3ee30c69o9bz5Y0tZ6V6z9f9Q2Gt5/xHDnqz99uf"
        "Jp9XplD4nq1RPo7W91fO+P5lVcf6un5NHs9PvbHjlfsGLw6de8uUarN4uTp2hP6KoropqjumIl9NppN3z2m49Xj1Iifd2N2hrRyz"
        "MLFSeasSzTTNdUUxEzVM8REelZ2Hjxi4tmzHdboin6IV9oNNFWs4cXJiKfORPb6fD61joPiFvirVauD0jlvf7ho5dmMjFvWqo5iu"
        "iaeJ9jWaOXk0YmNdvXJ6tFFMzMyio33jZYL7cs79lYdtMx28THjHpXlsvX43Bodm9VPORR97vR+6jx98dqjZnmZn0pb0a6zVp24K"
        "caqrixlx1Jifxo7aZ/N70vxPT+Ng5vOvX+Va4HrPddVFJ+zfp/ErjGI7mVHdVAAGJniJllir5sg8g/Lj+Ey6VdsdOu5tk9HWqWNq"
        "aLtzMq06vJowrWRk5d+32XaqqrtNUU0xXzTTTTEdlPMzPPEddf1zbylfym3/AOisH9Agvlofts+l7+NOof29SmAdof1zbylfym3/"
        "AOisH9Afrm3lK/lNv/0Vg/oHV4B2h/XNvKV/Kbf/AKKwf0CqOmvyjukTyiM7S8zpC3HXuLI0y1XZxK68WzY81RXMTVHFqimJ5mmO"
        "/nuVqAHPAA7I7e+EY8ofaugaZoml9It7E0zTcW1h4tiNMwqot2bdEUUU81WZmeKaYjmZmexyH65t5Sv5Tb/9FYP6B1eAdof1zbyl"
        "fym3/wCisH9Afrm3lK/lNv8A9FYP6B1eAdpbHwnflK2b1Fyekq5cimqJ6lekYM0z6pjzPc9afg/vKm1HyrehCvXtdw7GHuPSc6vS"
        "9QnEomizfqiii5ReopmZ6vWprjmnnsqpnjsmIj8+L2S+BN/+g2+v4zf/AKlkHosAAADE9zpd5S/TVPQppm79fxYt169lahXp+k2r"
        "kdamciY485VHjTbppmuY8eIjxd0nkL8IHuS7qHTVTofXnzGm038maOf97fvVdvt6lumPe0tbm93wWvHdu6PDGfPWk9nZj4PDoT27"
        "r2wsvpJ3FYt7l3TrGdemvM1KIv10TFXyqp63Py6pmZmVSfC3bV25szH2Xq2g2cTSNwZ967byLeLappm9Zpp5iqY48J7OXUrol8tH"
        "pM6A8nVsLaOq2adIvXJiMHMsxdtU1R2TXTE90zPKuOlrpk3d04brubi3jq93VtSqp6lE1fJt2qPxaKY7KYaGPk93rS1evn9UjauT"
        "3ibxbp5fRwGPu3VseuJqvUZNPjRdoiOffHHCf7TysPeOPcotxNGTRT9+xa55nifGPTT61VN/oGuXds65h6rZmecauJuU+Fdv8Omf"
        "bHP1I7U6SuWk+HG1vLb92/i1F8c/FO8Paf4Pvp71DpC2TlbJ3JmV5e4tt26JsZd+qaruZgz8miqqZ7aq7cx1Kp8YmiZ7Zl24eXfk"
        "t5lWzOnvZWp49cxi6lenTbvbxFdrItz1ef5cWp9sPUOO6Oe9t8C4h/yOki9u9Z2lDcS08YM8xXtPVlpZVPWx7kepqtO//qa/YsSL"
        "UX0r2eMe7VHfFMzC7dKv/GdMxL3PW85Zor59PNMSprpW/wBku/vZW7tfn/2a0nnv+KWef5kAg/Tnd50TSMeJ+Vdz6Z457+KKv8Ye"
        "e+VunH8r7yrtu7Ly8yqno+0jKu2sbGor6tOXVbifO359NVcxNNM+FEdnzp57leXLue9s3oT1LWMerqZOPZvxZqjvpuV2pt0z7pri"
        "fc8Z72+NW6NszS9U29nXNO1jHv0zj5NqflUdXtmff2R70Lr8s8+PBHaZ3n6QmdBiiaZM094jaPq90N8dDPR9HRhquj5W3dKwtFsY"
        "N2eYx6KfM000TxV1uOeY4555fn91TcOoWdVzKMXUZrxqL9dNqrzdPFVEVTFM93o4Xf0reXz0x9MOz6ts61r9rG0q9R1MmjT7EWa8"
        "mn0V1R28eqHXV9zeFkmNqx+D3p4y4one09fVLdB3rFeRRY1aKbVFU8Rk244ppn91HhHrh2r8ljph1Lyc+k3E1qi/dr2vqFVvH1zE"
        "pnmi5j89l+I7uva560T409anul0nmImOJ7nYbye8id17WzdMyPv13S7lNuJq75s1xM0xPsmKo9nCscSmeH0jW4OnLMbx9f7sl8V/"
        "eInBl67vePGyLeXj271q5TdtXKYrouUTzTVTMcxMT6Jhqqa8kPcd/cfk+7TnLu1XcvT7NzTLtVXfPxe5Vap7fH5FNC5V5wZa58Vc"
        "te1oifxU/JScd5pPkIjvazFeNd9dKXIvvOP9Gr/es7wh3Qjc83qe5LHb86zc7/38fmWyqDoY/ZPuL0eas/8AqrW+AAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAxPdLL4u1+btV1fixMj5M7dVIb51OdT3Pm1c827NXmaPZT2fbyh+v5fxXT64pniu5PUj8/1OUu3JvXblye+u"
        "qap988oxuq9zk2bXhTT1vfM/5Oo6LDFeTH5R+zg3EdRN5yZp72mfzcIAsiopPte/18K5ame2ivmI9UuZRLb2XGNqEU1TxTdjqe/w"
        "S1B6mvLkn1WPSX58Ueg5rC3bnYlEUVzTkUR2R5zv+lwo0r46ZI2vG6TxZsmGd8dtklq3xf6vycW3FXpmqZcRqWtZeqzHn7nyInmL"
        "dEcUx7mxGOmnxUneterLk1efLHLe/QamNkV4mRav0TxXariumfXE8tMZ5iJjaWrEzWYmHYjAzKM/CsZFueaLtEVx7JjluES6Msyr"
        "K2taornmbFyq1E+rvj7Utc2zY/CyWx/KXbdLm94wUy/OIkAYW0MVdtM8d7IDwy8v/wAjPpT0Lyjd5bm0fZ2s7p23uTUbuq4moaLh"
        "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"
        "KZrw3U7Vn1mNv2/BZ6cU0mSN8+Pr90uvGyejzZnRFpE2dvaPh6LavcU13LVM1X8ifCKq55rrnnujmfVDsd0K9E2b907G6dx4tWJX"
        "ZiZ03Tb0fLtTMcTfux4VzEzFNP4MTMz2z2T7ZfQttPYt+jK0/TfPahTHEZ+ddqyL8eyqvnq/yYhOYjiHv2e9h/cNV/yXFMvjZ+8d"
        "5iJ+e89Zn5fJqa3i056eDgry1IiI7mQdZV1p37kWrVVU+EKi6SNTi3jXImeO+Vma7mxYx5p59qkN1Tc3Jr2HpVmea8u/TZ7PCJn5"
        "U+6OZBa3RVptWmbD0qmunq3L1E5NXPprmao+qYS5p49mjHsW7Vqnq26KYpppjwiI4hqAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAqH"
        "pR0qcPXaMumni3lUczPh16eyfq4V7reFOZg1xTHNyj5dPr9MOw27dAo3Fo13G7Kb0fLtVz4Vx3e6e5Rl+zcxr1dq7RNu7bqmmqme"
        "+mY74XjhOq58UV/yr+nk5T7Q6DwtRa23w36/f5/yrwc5ruizbqqybFPNE9tdEeHrj1ODXnHkrkrzQ5nlxWxW5bADIwgAANXExbmb"
        "fi1ajmqfHwiPTL5MxEby+xE2naHPbVtTFm/cnuqqimPdH+aQ4uNczMm1j2aZqu3a4ooiPGZltMPFowsaizR3Ux3+mfGVhdFmhfGs"
        "+7qdyn73j/ItzMdk1z3z7o+1VtdqYxUvm/D9l34XorZ8mPTR59/p5rK0vT6NM07GxbfzLNumiPXxHe3bEdzLmszNp3l26tYrEVjt"
        "AA+PQAAAAAA8i/hvv2edFv8ABmd/bWnro8m/hvtBz51/os1iMa5Vp042dhzkRTzRTd69quKJnwmaeZiPHqz6JB5ds09/uk83V+LP"
        "0Pu1YuXblNFFuqquqerTTEczMz3RHrB+mDycv2vfRh/FbS/7paWIhHQbo2Xt3oV6P9J1CxVjZ+Bt7T8XIs1xxVbuUY1umumfXExM"
        "e5NwAAAAAAAAGnkWLeVYuWbtMV2rlM0VUz3TExxMNQB130+1e2XujM0e9M8Y9zi1VP4due2ifo498SuPb2rU3bdPNUTTMIz0y7Ru"
        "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"
        "Nxj9E+kWpibl3KvceE3Ipj6oTYZJ1+pmNueWCvCNDWd4xQ4bTdo6TpVcVY2BaorjuuVR1qvplzHcyNO17Xne87yk8eLHijlx1iI9"
        "OgA8MoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD//"
        "2Q=="
    ),
    "3_2.jpg": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAMCAgMCAgMDAwMEAwMEBQgFBQQEBQoHBwYIDAoMDAsKCwsNDhIQDQ4RDgsLEBYQERMU"
        "FRUVDA8XGBYUGBIUFRT/2wBDAQMEBAUEBQkFBQkUDQsNFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQU"
        "FBQUFBQUFBT/wAARCALQAtADASIAAhEBAxEB/8QAHgABAAEEAwEBAAAAAAAAAAAAAAcFBggJAQMEAgr/xABTEAEAAQMDAQMHBQoJ"
        "CQgDAQAAAQIDBAUGEQcSITEIE0FRYXGBCRQikaEVIzJCUlNikrHBFjhydIKVsrTTGTM0NVR2otHhJDdEY2RzdcJD8PGz/8QAHAEB"
        "AAICAwEAAAAAAAAAAAAAAAUGAwQBAgcI/8QAPxEBAAIBAwICCAQEAwUJAAAAAAECAwQFESExEkEGEyJRYXGRoTKBscEUM0LhgtHw"
        "ByNDYnIVFiRSkqKywvH/2gAMAwEAAhEDEQA/ANqYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA45OQcjjnuRlovlG7E1/q7rnTTF1jjdmj2fPZOLetVW7dUcU1VRRcqiKa6qYrpmqI8I"
        "n08TxkrjveJmsc8dZ+ECThbGqdS9qaJTVOfuXSsXjxpuZlvn6ueUVdYfKp2/t3p7uLJ2XrODrO7LOFcr07Frs3blm5eiPoxVMRET"
        "6e7mOZ4jmOWGL0m0Vm0Rz75SGLbtbnjnFhtb5Vmf2T4MKehHyiOJvXpzYu7k0XIvbuw66rGdTptNFrGuem3cp7dUzT2qfGnv4mJ9"
        "HC4dV8t/Or5jTNq2LXqqzMya/sppj9rprMtNDmtp888Wr3hL7f6NbrueKufTYeaW7TMxEfeWWFzIt2q7dFddNFVyezRFVURNU8c8"
        "R6+6JfcVxM93e1MeV91g3fv3M2jveL9rTdQ2rl+cxKcCK6aLVddVNVN3iqqeaoqt008+mKuPBIOn+Uhv3e2h4OqTu7UabWZZpu9j"
        "GuU2YiZjvj6ER4TzHwds+THi0WLW0nxVvMx27THlPzjrCU0nofr9RrsmgyWrS9KxbrMzzE+ccR14npLZN2ofTW5o/WDemh6pj59j"
        "cuq3rlmuK/NX8uu5buRE8zTVTVMxMT4Nh+2Nesbo2/p2r4s84+dj0ZFvv54iqmJ4+HPHwamm1ddTzxHEw1N/9GtRsHq7Zbxet+es"
        "c9Jjynn7fmqgDeU8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcTPCHOr/AJSmmdKN"
        "cp0adIytV1GbNN+qKLlNq1RTVzxzVPMzPdPhHqRDqflt69e5jA23p2NHonIv3Lsx8Iilo5NbgxzNZt1hbdD6K7vuGKufBh9i3WJm"
        "Yjn6zz9mW2raxg6Dp2TqGpZdjAwMa3N2/lZNyLdq1RHfNVVUzEREeuXGka3gbg03G1HTMyxqOn5VuLtjLxbkXbV2ifCqmqnmJj2w"
        "149Xutu8+sex9b2tqudi2dL1THmxcx8XFpoiZ7pp5qnmruqimfH0IE8nzqPr87Ty9n5GsahZtaNdq8zhU5Vym3bt11T2qYpieIiK"
        "+1+s3MeTHm0OXV4uZnHMcx8J6c/Xokf+52sw67BotXkrT1sW4mOZ616zHl146twuo7j0nSImc7U8PCiPGcjIot/tmGP/AJUPlg6Z"
        "0Z6c3da2hc0fd+t0ZdmzVg/PJ7Fu1VMxVcqmjmeImIp4j01RPhDD25Pnapqr+nVPjVX3z9cvJq+l2Nb0rL07JpirHyrVVquPVEx4"
        "/Dx+CHwbvSuelsuPmnMcxz5ea5T/ALOMcYbf+Jmb8Tx7MRHPHTnrPTlmptzy4en24tp6TrNmnUrl3NxqL1zFsYvamxcmPp25qqmm"
        "JmmrmOY8eFN1Ly3tLt9r7n7Xzsjx4nJybdqPZ3UxU1/dEtE1zbOm6tperYlyxj2MrtY1y5McXOYmK5p/RnimefbKSnO66m+l1mTD"
        "gvE0iekx16T1jr18u/xbuxeh216rQ4tTqsV/HMe1W0zHEx0npHE8cxzHwfflh9et171zNm700abu3snamZN61axMy5VRNVdVE03K"
        "6e6J4miKZ7u+muYSRpflk9QN6aBh6nh6ri6fZzLUXOxi4VuJomfwqeau1PdMTHwRNrmkWNf0bN03J58xlWarVcxHMxzHjHtieJ+C"
        "lbA2hOx9uW9KnNqzuzdruecqo7ER2p54iOZ4j98y75dzrqNrpivfjLS3TjzrPXrMe6f1Smn9FNJpN2nJTT1tp7U/q6+G8T5eLmfa"
        "ifrCVtS6z771eKoyt26tVRV3TRbyJtR9VHDGnrrTl6DvDRt927l2/lzepozL12ua6rtVMfRmqqZ5ntUdqnv9UJjdGbg42pY9VjLx"
        "7WVYqmJm3eoiumZieY7paG17nfQaqM9+bVmJi0c96zHEwsG6bDp9borafTVrivzE1tFY9m1Z5ienDnEvWcrGs5FiI81eopuUTxx9"
        "GY5j7Jd/M8xPqcREREREcRHdEQIW3EzPHZZo54jxd0bbI2Jqm0upG4Mu3aoo2/m0VV26ouRzNU1RVTT2fGOJmuPckkG/rtdl3DLG"
        "bNx4oiI6efEccz8fejNu27DtmGcGDnwza1uJ8vFPMxHw9zwa/ouPuLRc3TMqJ+b5VqbdUx4xz4THtieJ+Cn7H2nTsnbtnSqMu5mx"
        "brrr87cpin8KeeIiPCP+qvjDGqzRgnSxb2JnxcfGI45+jYnR4LamNZNf95ETXn4TPPH1GcXkg7n+7nSqnT7lfav6RlXMXj0xbq++"
        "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"
        "2pp25tq6tja5oWoW/O42diVc0XI54nx74mJiYmmYiYmJiYiYXAwC+Rez7+V5MO4rF27VctY+6smm1TVPPYicbGqmI9UczM++ZZ+g"
        "AAAAAAAALD616r9zNg5tETxXl1UY1Puqnmr/AIYlfczwhXyjNT5o0XApq8ZuZFUe7imP21K96Qaj+F2vPeO8xx/6un7pnZ8Pr9fi"
        "pPv5+nX9mMGs4k6jre5LMRzVGm2+z74ntR+xG3PPelvTIive2tc99PmLFM/UinLtxZyr1uPCiuqmPhMvO9nyfixe6tJ+tYfUe2X7"
        "4/dFZ+zqAWVOAT3RzPdHtdmNYu5lfYx7VzIrn8W1RNc/VA4mYiOZdYubTumW7dWiJxdualcpnwqqx6qI+urhc+n+TlvnO4m5p2Ph"
        "Uz6cnLojj4U8y54n3I3LumhwfzM1Y/xQjITjg+Shrl2InM1zTsb1xat3Lsx/ZhcuB5J2lW+JzdwZt/1xj2KLcfXPadvBKHy+lG04"
        "v+Lz8omf2Y0k93j3e9l3p3k17JwuJu4uZnVR6cnLq4n4U9ldGm9LNoaRMTi7b06iqPxq7EXKvrq5l29XKHy+m2hr/Kx2t9I/ef0Y"
        "RYeFkahXFGLj3squfCmxbqrn7IldeldHt6azxOPtzOpon8fIpizT9dcwzZx8e1iURRYtUWKY/FtURRH2Pue+eXPq4Qeb04z2/k4Y"
        "j5zM/wCTFLSvJe3Zm9mcvI07TqZ8YrvTdqj4Uxx9q7tM8kzFp7M6luO/d9dOJjU0R9dUz+xP47eCqBzele65u2SKx8Ij9+Z+6LdM"
        "8mzZOD2ZvY2ZqFUeM5OVVET8KeyunTelez9I4+a7b06iqPCquxFyr66uV0jtxCDy7nrc/wDNzWn/ABS6sXDsYNPZxrFrHp9Vm3FE"
        "fZEO2fpePf7wco6es8yuva1/t6fVb9NFc/b3q2tbal7s5V63P41Haj3xP/VdK06O3iw1VvVV8OawA3GqAAAAAAAAAAAAAAAAAAAA"
        "PHrGpWtH0rLzr88Wsa1Vdq7/AEUxy9iPutmpTi7Qpw6J4rz8iixx6ezH06vsp4+II92Ph3tXz7uoZXNeRk3Kr1yqfyqp5n9qb9Ew"
        "osWIqmOJ47lg9P8AS4t41qeO+Un26It0RTHdxAPsccgOQAfNyiLlE0z4SsPeejRdsXI7K/lJ3Bixexpnj0AjPozqk6XuDVNDuVfe"
        "79PzqzE+iqnimuI98TTPwTEgHIvfwa37pOfE9mijKpouT+hX9Cr7KvsT7E8g5Q11h1OdX3Tpui255tYlHzi7Efl191PPupif1kyS"
        "gHS7v8Jd66rqU81UXsqvsT+hTPZp+ymASJs7RotWLcRT6O9fNFMUUxEeEKZoOLFnGiePcqoAAAAKVreFF+zNUR70Ibzx72hanj6l"
        "jRNN/Fu036Jj1xPPHx8PiyBu0Rct1Uz6YRZ1C0uK8a5PHfAJN03Ptapp+NmWJ5s5Fum7RPsqjmP2vSsPovqU5uyreNXPNzBvV43t"
        "7MT2qfsqj6l+AAAAAAAMRflV/wCJHvj+cab/AH2yy6Yi/Kr/AMSPfH8403++2QaEZ8QnxAbo/kV/4tG6v967/wDdMZsFa+vkV/4t"
        "G6v967/90xmwUAAAAAAAAHFXgxp64an8/wB+5FqKu1RiWbdiPZPHan+0yVrmIp5nw9LD3c2pzrW4dTzp74yMm5XHu7U8fZw849N9"
        "R6vR48Ef1W5/KI/zmF19FcPj1V8s/wBMfeZ/tKzNF7936/V6osU/8L17B6F43UWnVc+9rdeDOPn3cevHtY8V1RxPMTzNXpiY9Hoe"
        "PQOZ3NuSf/NtR/wJC8nzO8xufeenTP0a79vJpj28cT+2FV2jJWustS3nSn/xr/m9a3DU6jS6fLl0tvDatae6enSJ78+96MTyVdsW"
        "v9I1TVcif0arduPsplWcPyb9jYsxNeDl5UxHH3/Mr4n4Rwk8XrwxHk86yb5ueT8Wot+U8fpwtLTekuzdJmKsbbenxXHhXdtedn66"
        "uVz4mFj4NEUY1i1jUR3RTZtxRH2RDuHZE5c+bPPOW82+czP6k8z4zM+8AYAAAAAAAAAPF4dW17TdBox6tSz8bApyLsWbM5N2m3Fy"
        "5PhTTz4y70pbJbw0jmfdDi1opHNp4h7gHRy9ujX/AJvqePVzxE1dmfj3L4R3EzTMTHjHfCQMa/GRj27keFdMSnNuv7NqIbX19qtn"
        "aAmUWAAAAAAAAAAAAAAAAAAAAIg60ZM5O5NAwPRbt3MiY9szFMfslL6Aes+5tP25vHUNY1fJjF0vR9Mpv5N6qP8AN26e3XVx658O"
        "I9MzEHbrJ3XHrnUzavRjZde4936tY0fS7PFFNdzmq5euTHdbtURzVcrn8mmJn090d7DnqN8qxrN/Nu2NhbMxMbCpmYoztx3aq7ty"
        "PRPmLUxFHumuZeLoXsXI8vrqxre9N+XsiztDQpjH03QbN2YpsUVd9Nvn8qYjtXKvGqqePCIiKp5f3kn7E6SdFr+99naZRpGbp1+1"
        "auY3nqvN36K57Pp574QmbLqc9Jvp+Ir95TOLFpsN4pqOZt9oWFpPyovVvDyorztG2pqWPzzVZjFv2KuPVFcXauPjEsrfJ6+UH2L1"
        "n1LF0HWrFzZO6MiYt2MXPvU3MXKr9FNnI4iO1PoorimZ8I7UtL9rfmVRX9+wrVdH/l1zE/byuzQMzF3TZrjGria6Y++Y9zurp9vH"
        "q9sIz+M1mk9vL7VUnbR6TUR4cfsy/Q7TPajlywx+T58pjUt/6Nf6fbwzK8zcmkWPPafqGRVzcz8OJimaa5n8K5amaYmfGqmqmZ74"
        "qlmbHfCzYM9NTjjJjnmJVnNitgvOO/eHLozLfnMauPY73zXHNFUeuGwwoJ6pYU02a66Y4qiJmJ9seCatDzfunouBl88/OLFu7+tT"
        "E/vRh1Lx+ca53etenS6/OT0/0OuZ5mMeKO79GZp/cCrbmz/uVt3U8znibGNcuRPtimZj7UP9LcCYx7XMc1cR8ZSL1YvTY6e61MeN"
        "Vqm3+tXTT+9gb5TnXLVsa/pHR7ZWZVh65r02req59mvs149m7PFFiiqO+mq5HNVUx3xRxEfhsObLXBSb2ZsOK2a8UqmHrp8orsjp"
        "Ll39A2vh1763BjTNu/OJfi1gY1yO6aa7/FXbqifGLcVceEzEsZdR+VD6u5WX5zF0naWDYieYsfM796ePVNc3o5+EQyw2Z8nV0n0P"
        "ZNnStV0u5q2q1WYpvalXdmmuK+O+aIjupiJ8Ialeulm/0q6vbq2liU2MvF0jPuY1u9VXM1V0x4c8envQepnX9LVmIifcm9NXQzzW"
        "YmZjzln30z+VYzqc21jdQtm2PmlUxTXqW27lXatx+VOPdme1Hp+jXz6olnn086j7b6rbWxdxbU1fH1rR8nmKMjHq/Bqjxorpnvor"
        "j001REx6Yfnr0ne2Nl36LObR8xqqniLs1dq3z7Z9HxZI+TL1z3D5Nu/7OtYdd3L25mVU0a1pVM80ZNj87RHhF6iO+mr0xzTPdPdh"
        "w7jk094x6vtPmyZ9vxZaTfTd48m6geHRNZw9xaRhapp2RRmYGbYoyMfIt99N23XTFVNUeyYmJe5Z4nlWhZ29sSLmPd7ueaeV4qBu"
        "q128aZ/RciwuieT831ncGBM91XmsimP1qZ/+qXELdM7nzXqZlWvRewrkce2K6J/5ppAAAHEzFMcy6fn+N+ftfrwDvHR8+xvz9r9e"
        "D59jfn7X68A72Ivyq/8AEj3x/ONN/vtlln8+xvz9r9eGI/yqeVZu+RLvimi9bqqnI07upriZ/wBNsg0LT4hPiA3R/Ir/AMWjdX+9"
        "d/8AumM2Cte3yLeRas+TVuqLl2iiZ3XfniqqIn/RMZsC+fY35+1+vAO8dHz7G/P2v14Pn2N+ftfrwDvHR8+xvz9r9eHbRcpuUxNM"
        "xVE98THhIPoAAAFB31qv3F2fq+ZE8VW8avsz+lMcR9swxH44jj1RwyI6+ap8z2bbxYq4qzMmijj10081T9sQx3nweJem2o9ZrqYY"
        "7Ur95/tw9S9FsPg0lss97T9o/vyt7bv0twbkq/8AU0R9VCv9LM77mdXc/meKb0WaavdVTNP7eFA2z36xuOf/AFkR/wAL7wL9WD1E"
        "yLlM8VVYdq7T76a0Hjyzh1N7x5VrP08E/s9D1OP11c+L30iPtVlcPjHv05Ni3ep/BuUxXHumOf3vt6nExMcw8Y7dwBy4B8XL9uzX"
        "FFdyi3XPhTXVETPwl9+Hj3OZiY6y45iQBw5D0T7PH2PHrOTk4WkZ2RhWKcnMtWLlyzYqniLlcUzNNMz7ZiIYobazt3+VLr9zC1LW"
        "Y0PRtOx6LmRZwKKqaKqpniPoTV9KqZ5/CmYiI8Fl2nZLbnjy6nJljHhxceK09ZjntxWOs8z0Q+u3GNHemGlJvkv+GI6c8d+s9IZb"
        "2si1kTVFq7Rdmnx83VFXHv4dn2scdV8k29t/GnUNm7o1DH1ux9O1Temm3FyY8KYro4mmZ9sTHrXz5P3VbL6h6Vl6brdHmdyaRci1"
        "lRNPYm7TMzEVzT6KomJpqjw5jn0s+s2XBGktrdu1HrqUmIt7M1tXntPEzPMTPTmPPoxafccvr40+rxertbt15ieO8c+/4KDr3lVa"
        "Tt/qFl6Ff0u7VpOJfnFyNUou8zTXE8VVRb476YnmPHmeJmI9CWNz5t67szVszSciJyJ0+9exMizMVRNXmpqoqp9E+iYY39Htk4PV"
        "DN6sYmoUdm1lZUebvxTzVYu+evVU1x7YmI98cx6Vy+TtvrJ2/qmf003NcopzdPuVUYNVVcTTcpifpWYn0xxPap9kzHohad32PRYq"
        "2tt9J9bpopOSszz4qzWtvFHPumeLR246oXQ7lqMkxGqt7GabRWe3hmJmOPzjrE+9dnkx7t1DeHTKnI1XUL2pZ2PmXbFd7Iq7Vzs8"
        "U1UxM+nuq8ZWn5Ztm1XtLbdyr/OU6hcpp9fE2p5/ZCibA3HY8nbqhuLa+v11423tQrjJw8yaZqopjmexVxETPE0z2J454qoh87q1"
        "615SHV3QNG0e3cyNraNV84y8muiaablM1RNyrie+Iqimm3TE988zPCS0+3TpfSKd4x140kROXxRHFfDNZ6R5c8zx4e7Uy6uM20/w"
        "F55zzMU48+Ynv8uI55TB0G31Vv7ptpuZfuec1DFicLLmZ75uURERVP8AKpmmr4ykNjp5PsTszrBv/ZsVTGJTcqybFPojsV93/Bdp"
        "/VZFvP8A0k0mPR7lkjB/LvxevyvHi+3PC07Rnvn0dfWfirzWfnXoLw2zf89plNM+Nuqaf3x+1Z6v7TyOzkXrMz3VUxVHw/8A6h9D"
        "fw5oj3tzWU8WKZ9y5wFmV8AAAAAAAAAAAAAAAAAAAAa7flNN3XtJojQLFc0TreVYi/x+NYsWouTT7prqt/U2JNX3ypti7b6sbUuT"
        "TVFm5gXuJ/Fmr71H18Qj9feaaa8x7m/oKxfU0iWP/k7+WvrHkq7oz8XF0q3rujZ9um5mYldzsVRX+LVRV6J4eLyufLv3P5UmJiaL"
        "9zre3Nr413z8YFq5Nyu/cjwquVenj0RDG/ckVRuPP7Xj2qePd2YU9HYLTXBWkT04SuatbZrZJjryPTpmp5Gh6lY1DEnjIsVdqI9F"
        "cemmfZMdzzDvMRaOJ7OO3WGcnRHc/wDBHeex9/aZVVRj2crHyK+zPfVj3fvd6if6Fdce+G4iieaWmzoftu9keTzoV+/RVzXiX6qO"
        "fyfO3Oxx8OOG43T4mnBx4mOJi3TE8+6Fd9FdT48mr0sTzGO/EfeP2dd3rz6rJ5zD0OJ8HLirwl6AryLepEf9kurh6Qf93ek+67//"
        "AK1rc6k3YjFue2VzdJKJt9O9GifTRXX8JuVTH7QeTrXkW8Xp3qN27PZs012arkz6KYuUzM/VEtHe6uqOo17y1Pf8XZjVLmfVqVmq"
        "fxau396p90UxRT7obs/KRsXb/Q/ePmJ7N+nT7lVE/pRHc0HbuiZ2tZ7P4MVWufdx/wDxA7n7V8WPymU7tkRFMt/OIZt6h8sHum/s"
        "L5hibOxMfdFVjzVWqV5E1Wqa+OJuRb9fp4YAa5reduTWc7VtSyK8vUM29VkZF+ueZrrqnmZn4vCMlr2v3lzTHWn4YJiJjie+E19A"
        "9Vq1+zmaDkz5y9h0Rfxqqu+ZtTPE0/0ZmOPZV7EKJg8lDTbuqdYbVq3TNVFOm5VV3iO7s/R45+Mwgd6iv/Z+a9v6Ym0fl1/s3tLa"
        "a5q8efRt28gXdF7U+i13b+Vdmu9tzULmFaiZ5mMeuIu2o90duqmPZTDJhiv5D+mXNNu79p7osVX8Ls0/p+audqfqmj6mVCa2HU21"
        "e2YM1u8x+nRA66kY9Tese8Ubckc4vwVlRdzVdnF+CeaKK9kzNHVbH48Kse/E/VE/uTchPYUee6qUzxzFvFvVe7vpj96bAAAatvln"
        "utO69t5eyNh6PquTpWhajh39R1C3iXarc5lUXIt26Lk0zEzRTxVPZ8JmrmeeI41TfPcj8/c/Xlse+W3/AO9zp1/8Fe/vMtbYO757"
        "kfn7n68nz3I/P3P15dIDu+e5H5+5+vL5ryr1ymaartdVM+iapmHWAAA7LeRdtU8UXK6I8eKaph9fPcj8/c/Xl0gO757kfn7n68nz"
        "3I/P3P15dIDu+e5H5+5+vLYV8j11q3Xh9dcrYF7VsrN2rqelZOT9z8m9VXbx79rs1U3bcTP0JmJqpmI7p5jnvphrvZqfJFfxw9P/"
        "APhdQ/sUg3qAAAAgTyiNS87rWlYFNXdZsVXqo9tVXEfZSiSfBePVzUful1B1aqmeaLNVOPT/AEKYift5WdPg+bd91H8TuefJ/wA0"
        "x9On7Pbtow+o0GKnw5+vX91vbX/1ruP+ff8A1cZk+Y33ptfov4d23PtmJ5c7W/1puP8An0/2Tcf3jXtu5HhHziuzM/yqSeurtX30"
        "4/8AYts9dRavvr/9GSmxcz59tPTq5nmqi35qffTMx+6FdWN0lzPO6JlY0z32L/MR7Ko5/bEr5el7bl9fo8V/hH26PHtbj9VqL0+M"
        "jHjylOrG79jbgxNH0W7aw8HUcHm3kUWub/nJrmmrs1z+DMfRiO78bnx44yHQH5YWi15Gy9G1mzT9+07P7E3IjvppuU93w7dFL0P0"
        "R/h7bxhx6mkXrbmOLRzHMx7M/XhUt+9bG35L4bTWY4np7vP7KfpvkhY+fhU5Gv7n1G9rF2mKrtVmKaqaK575jtV81VceHMzHKmY+"
        "p7p8mPdmnYOsand17Y+oV9ii9c5mbPhzNMTMzRXTE8zTE9mqOeO/wyE2RuSjd+z9G1q3McZ2LbvVRHormPpx8KoqhHvlU4NjM6O5"
        "9y7FPbx8rHuWpn0VTX2J499NUp/Q75rtw3KNq3aYyY8lvBNZiI8MzPETWYjmJrKM1O26bS6SdbofZvWPFE8z1jvxPXrzCWa8qzax"
        "qsiu9bpx6aPOVXqqoiiKeOe1M+HHHfyjvWPKJ6e6NzFe5LGXVHjGDbrv/bTTx9qpdO8a3uno7t/G1W1GTYztHtWci3XM/fKJt9mY"
        "n3w8ejeT/wBP9Dqpqs7axsmunwrzaq8ifqrmY+xVNPh2rTZc2LcvWTNLTERTwxE8TxPMz2/KE3lya3PTHfSeGItHM+Lnpz7oj/Nf"
        "en51nUcHGzca5F7Hv26b1q5T4VUVRFVM/GJhjb0mu09PfKT3ZtmqmLOLqdV2cePCOYnz9rj301VwyYoopt0U0U0xTTTHEU0xxER6"
        "IiGNHlOYd3ZXULZ2+8SmYqouU2r0x6arVXajn326qo+CW9Fppqc2p2ue2opaI/6q+1X9JaO9xbDjw6zzxWiZ+U9JZMT4Md9hRTie"
        "V1u+1id2Pcx7ld6miO7t8Wap5/pzM++UsdQOqWidPdrxrGZfouzftRcwcSmqPOZUzHNMUx+T3xzV4RCOfJi2lqF2Na35rkTGo7gu"
        "TVZ7UcT5ma5qqr49EVVccfo0R63G04b6Ha9brdRHhpevq68/1WmYnp/0xHMmuvXVa3TafFPNqz45+ERE/ryiPpB0gu9Ws7c9ydwZ"
        "GjYmNmcXbWPRNU35rqrmJn6UR3cT4xPiuTqf5OtHS7bWPunbOfmZubpORRk5HzqKJiKYmJi5TTTEcdmqImY7+6Z9SQPJk2Vrmzad"
        "4W9a029p8ZGfRNib0RHnYpivmqn1099PE+HemrJxrWbjXce/bpvWLtE27luuOaa6ZjiYmPVMSsm8+lus0e82rgyxfT18PsxxxaJr"
        "HiiZiOZ7z3meJRO37Fp9Rt8WyU8OWees88xPM8Tx5eSw9EnbHXrYul6nqelYuoWrkTNdm9TzVjXo7rlMVRxNPf6p74mJV/B0jbXT"
        "Pb+RVi42Dt7SLMecvXKYi3R/Kqqnvqn3zM+p97a2RpOy9v3NI2/jRpWLVNyunsTNdVNyqOO3zVMzMx3cc+qIQxa8lbUdczbdzdu+"
        "8/WsairteaoivtVf0rlVUU8+yn3KnhnQavJlx5NXbFpotzWkxa0zEzPaImaxMe+ZTmSNTp60tTBGTNMcTbmIiJ+c9eHm6C3bm/et"
        "O9d82bNdrSq4qx7FVccTVNU0dmPfFFuKpj0dqGRyl7a2zpm0NGx9K0jEowsCxHFFqjv5mfGqZnvmqfTM98qoi973Gm56ycuGvhx1"
        "iK1ie8VrHEc/HzlubbpLaPT+ryTzaZmZn4zPMj3aLf8Am+qWKvRM9mfj3PC5pqmiqKo8YnmEJS3gtFo8klevirNfekSJ5cuuxdi9"
        "ZouR4VUxV9bsXGJ5jlVAByAAAAAAAAAAAAAAAAAADAj5UPYtzWNA0ncWPamu5pEU3rsxHM+Yqqm3cn3UzVaqn2RLPdEflDaBjato"
        "+m1ZuNRl4Nyu7g5Vm5HNNy1do4mmfZPZ4+LDmxxmx2xz5s2HJOHJXJHk0Tb82rf+a2taxrc3KLdPm8qKY5mmn0V+6PCfgsaJiY5j"
        "vhm/1K6H6h0T3RGHft3MvbOdXP3K1Ounmi7R+YuT4RdpjumJ/Cj6UcxM8WBqPkxbf3benI0zNv7fyLnfVbtURdsTPsomYmn4Tx7H"
        "ns7xj2y86bX8147Txz0/Lr8phbrYP4iPXYOvPkxfXN036dax1X3lgbZ0S1NWVlVc3b8x9DFsxP071c+iKY+ueIjvlkptHyCMfUsu"
        "3Orb2vVYnP0reDgU0XKo9XarrmI+qWVPTzpbtDoloE4O3dOjDpvVUxeyKpm9lZlzwpiqr8KuefCmI4jnuhXN39OtDpcU49umcuae"
        "kdJiIn48xEz8oieffDvi2/JeecvSvmuLYvS/T5ydnbK0y1MYNquxj9mfGMWxEVXKp99NHHvrZ0U+CJOhnTDJ21Yv7g1uz5nW8+3F"
        "u3jTPM4ePzzFuf06p4qq91MejvluI4Wr0K2fPtW3TfV/zcs+K3PeOe0T8fOfjKB3TVV1OfjH+GvSHL4vVdm1XPsfbxare8ziVT63"
        "oKGRH1PzIt4tzv8ACJlJew8L7n7M0SxMRTNOHamYiOO+aYmftlDu/aqtW1LH0+3315N6ixTEeuqqI/enyzapsWaLdEcUURFMR7I7"
        "gW/1HwI1LYmu49VPbpqxLkzT+VERzx9jRXv7pzc0LdW5No5cTR81v12bVcx425nt2bkeyaZolvyy8ejLxbtiuOaLtE0VR7Jjif2t"
        "dHlEeTtmb8xY3Dt7FnI3VotNWJl4NuPp5+PRVPdTHpu0TzNMfjUzNPjFKG3TBfLh8eL8VesJXbs9cOWa3/Dbo1aZ2Bk6TnXsLMtz"
        "ZyrM9mumfsmPXE+MS6WVd/p3oPUPCt2dTx6vPW+aKMqzPm79mee+nmY9E+NNUePoeHE8iadVyKfmm85s48z4ZGn9uuI99NcRP1Qp"
        "tfSfQY441dvV2jv0mY/LiJ+6evocsT/u45hjFNUUxMzPER3zMs8vIi6H5O09sZ+8tex6sXUNct0W8Oxep7NdnDie126onwm5VxPH"
        "5NNM+lX+kvkVbH2Jl42r6rcv7u1SzMV2p1CimjFtVR4VRZjmKpj9Oavcyj2JsfJ6pa1OFZiujQcevjUs6nuiqI8ce3V6a6vCZj8G"
        "OfTMQoe9ekVvSW0bJslZt459q3HEcR16ecR5zM8e7jq2sWnjRxOp1M8cdo/19kueTLtn7i7AvalXb7FzW8yvOp5jifM8RbtfXTR2"
        "v6SXnVi41rDxrVizbptWbdMUUW6I4pppiOIiI9ERDte77fo6bfpMWkp2pER9PP8ANSM2Wc2S2S3nItrd9/sY9cc+FK5JniOVgb71"
        "CKMa9PPHdwkGFbfSK1OVvrV8nxiziRb559NVfP8A9EyIw6F4U/c7WNRq/wDE5UWqfbTRT/zqn6kngAAw7+UI8hTK8rrStA1Tbmr4"
        "mjbt0Km7ZtRqMV/NsuxcmKpt11URNVFVNVPNNURMfSqiY74mMBZ+Ru68c/6ds7+tb3+A3fANIP8AkbuvH+3bO/rW9/gH+Ru68f7d"
        "s7+tb3+A3fANIP8AkbuvH+3bO/rW9/gI/wCuvybXVjyeemeqb63Rl7bu6Lp1dmi9Tp+fcu3pm7dpt09mmq1TE/Srjnv8OW/5iL8q"
        "v/Ej3x/ONN/vtkGhEJ8QGSPk2+QN1L8qbZWdujZuToFnTcPPr065TqmbXZuedpt0VzxTTbq+jxcp7+fWln/I3deP9u2d/Wt7/AZc"
        "/Ir/AMWjdX+9d/8AumM2Cg0g/wCRu68f7ds7+tb3+Af5G7rx/t2zv61vf4Dd8A0g/wCRu68f7ds7+tb3+AzG+T5+Tk1jyYN4ahvn"
        "fGtadqW4rmHXgYWBpNVddjGorqiblyq5XTTNVcxTFMRFPERNXfMz3Z8AAAD5rri3TVVVPEUxzMvpQ97ah9y9paxlc8Taxbk0z7ez"
        "MR9sww5skYcdsk9oiZ+jJjpOS9aR3meGKGrZs6nqubl1TzVkX7l2f6VUz+95J8CI4iI9UcE+D5Xtab2m095e/wBaxSsVjtC3trf6"
        "03H/AD6f7LjfP3vTsLJjxx821Xz6fHg2t/rTcf8APp/su3fNrzu1c+Y8aKabkfCqJTfPG4058/DH1iI/dL88ayv+H7xCWOk2b5nW"
        "8zF57r1ntR76Z/5TKVUCbF1P5nrukZXa4orqopqn2VxxP7U9+C6ejmXxaScU96TMfXr+vLzHesXg1Pi98fp0FsdTtq/w12BrujRT"
        "2ruTi1eZ9l2n6Vv/AIqY+tc7nw8PFcdPnvps1M+OfarMTHzieVby465sdsd+0xMfVA3kibonUdh6hot6ri9pGVNUU1eNNq7zV8Ii"
        "qK4ULygN8U9UNX0rp1tO7TqWRey6a8zIsT2rVNVPPFPajumKOaq6p8I4iPFXd0eSri6trmo5uk7lzdFxtTvzdy8Oi1FVuaZntTTT"
        "xVTzHamZiKuYjlIXTfpBt3pdi106RjVXMy7T2b2fkTFV65H5PPHFNP6NMRHr5emajc9l0+vvventN8tvarj8MxFbzHWbWnvxPMxE"
        "efmp2LR7jl01dty1iuOOk255m1eekRHl06TyunRNJs6Do2BpmN/o+HYt49vu45popimJ+zl7QeXXvOS03tPMz1ldK1itYrHaBZXV"
        "/pzT1R2VkaNF+jEyou0ZGNkXKZqpouU8+MR38TE1R3eteo2NLqsuiz01OCeL0mJifjDHnw01GK2HLHNbRxKB9k+Spp2nZ9jUN16r"
        "c3NkWIppt4sxVTj0xT+DFXamaqqY47qe6n2Sneiim3RTTTTFNNMREUxHEREeERDkbu47trd2yRk1mSbcdo6REfKI4iP3a+k0On0N"
        "Zrp68c9/fPzmeoAiG8AAAAAAvTb97z2lWe/vp5on4SqSg7Su9rGv2/ya4n64/wCivLZprePDWfgrOevhy2j4gDZYAAAAAAAAAAAA"
        "AAAAAABbHUrRKte2XqePbp7V+i35+1Hp7dE9qIj38THxXO4nviQQFtvC0neu3r2ja5gY2raXlURTexMu3FduuPR3T4THomO+J8Jh"
        "ZOr+Qrpnn6srZ26MrRrNU9qNP1Oz89tUeym52qa4j+VNXvXjlYVWyN85uncTRjVV+fx/VNuqeYj4TzT8Et7b1am5ao+lzEwjtbt2"
        "l3Cng1OOLR/rz7tjDqMunnnHbhAG3/JL3ThXKacvdumWbUT314un3K65j2dquIj7UybC6I7f2PlUaj9/1fWaY4jUNQqiqu3z4+bp"
        "iIpt8+yOfakKmYqjmO+HKJ0Xo1tO35fX6fBEX989Zj5c88fkz5tdqc9fDe88OIjhyCztAWzunUabVquOe6mFczsunGtTPP0uEWb6"
        "16LVi5EVd8gpGy8Sdx9TMa5MdqzgU1ZVcz4dr8Gj7aufgnRHPRPQasLQL+rXqeL+p3POU8x3xap5ij6/pT8YSMAgjdeLO2upmbxE"
        "02c3s5dufXNXdV/xRP1p3Rr1u0KrI0bF1mxTze06v75xHjaq4ir6pimfrBH29vJg2R1dya9Xqt39vbjuxzXqmlTTRN+fRN63MTRc"
        "n2zEVfpLOxfIv3Ro+RFOJvHS8rHie6vJ065br49sU3JjlMWxdd89Ztx2ko4WVTkW4mJ74V7XbBtu5T4tThiZ/OP04b+HXanBHhpf"
        "ohDa3kvWrHm/4TbhyNWtRxM4WBa+aWavZVVFVVdUe6qlNek6PhaDp1jA07FtYWFYp7FqxYoiiiiPVEQ9o2du2jQbTWaaLFFOe/He"
        "fnPdhzanNqJ5y25AcVVRTEzPdEJhrPPnX4sY9U896GepGsxasXI7XhEzxCRdy6vTbtVzzxEQijS8Gre++8LCmma8W1X85yPV2KJi"
        "ePjPEfEEv9PdEq2/s7S8Ouns3otRcu93f26/pVfbPHwXE4hyAAAAAAAxF+VX/iR74/nGm/32yy6Yi/Kr/wASPfH8403++2QaEZ8Q"
        "nxAbo/kV/wCLRur/AHrv/wB0xmwVr6+RX/i0bq/3rv8A90xmwUAAAAAABH/XDO+Z9P8ANoieJyblqxHxq5n7KZSAhzyjM6qjTtHw"
        "4mezdvV3ao/k0xEf2pV/0gzeo2vPf/l4+vT90xtGL12vw1+PP06/sg1xxyOY8Y975ve2rd2nxXma/djwqz6o+qFR3FZ+caBqNuI5"
        "mrHr/ZypmyZ7VjVa/RXqF2Y+xX8m3F7GvW5jmK7dVPHviYSuqt4NZ4vdMfaIb+onwann3cfbh4ttZE3tA029TP0vMUTE+2I/6MmN"
        "LzY1HTcXKp8L1qmv6472LWxbnnNqafzPM0U1UT8KphkJ0zz/AJ5tWzbmeaseuq1Pu55j7JWjY8nqtwz4Pfz9p/uqfpJh4nxR/TaY"
        "+v8A+LqAX5RAAAAAAAAAAAAAHox8DJy/8zZrrj1xHd9bmKzaeIhxNor1mXnFbsbVya+Ju3KLUeqPpSqeNtnEs8Tciq9V+lPd9UN2"
        "mizX7xx82pfV4q9p5eDaXa87kzxPY7Md/t5XNHg+bVqizRFFFMUUx4RTHEPtP4MXqccU55QmbJ62834AGwwgAAAAAAAAAAAAAAAA"
        "AAAI86w7Tuazo9vVcOia8/Tua+zTH0rlqfw6fbMcdqPdPrWhsndFNdq3E19ycZjlBPUfZN7ZWp16xptuZ0e/X2rtFH/hq5n1fkTP"
        "h6p7vUCW9L1mmu3EVTzCsUX6LkcxVCE9u7wpqopiqvn4r1xNyUV0xxcBfXaiI55h5cnPt2KJ4mJlbNe4aYp/Dj61C1XdVFuieK+Q"
        "VPcWvxat1VTUjDFwb/UHdVnS7c1Rj8+cybkfiWonv+M+Ee2fY8+s65l67n2sDAt15OVfq7Fu1R41T+6PXPoTP082Pa2Vo/m66ov6"
        "hkTFzKvx+NV6KY/Rjwj4z6QXPj2LeLYt2bVEW7VumKKaKe6KYiOIiHYADpy8W1m4t7Hv0Rcs3aJoroq8KqZjiY+p3AMdKsTI2Bum"
        "/pV+qqbdE9vHuT/+S1M/Rn3+ifbEpS27uCm7RRMVPX1G2Lb3npMeammzqeNzXjXp8OfTRV+jV9k8ShzQ9wZWj5lzCzbdeNlWKuxc"
        "tXI4mmfUDIfHzrd6mO/ventRPphGmlbqouUR9PiVbo3DTMfh/aC7bl+i3HM1Qouq6zFFuqIniFCzdyUU0zzWsjce8IpoqimvgHxv"
        "fdMW7VyIr7ojxXv0h2jXoOh1ahmW5o1HUeLldNXjbt/iUe/vmZ9s+xZXTXZF7d+o29c1O3MaVZr7Vi1XH+kVxPdVx+RE/XPsiU5R"
        "HAOQAAAAAAAGIvyq/wDEj3x/ONN/vtll0x/8vHpDrfXHyV98bT23Z+da7ftWMrExeYiciuxfoveaiZ7u1VFExHPpmAfnXnxF06n0"
        "s3jo+ffws7amt4WXZqmi5j5Gm36K6Ko9ExNPMS6LPTjdWTdotWtt6vduVzFNNFGn3pmZ9URFINwPyK/8WjdX+9d/+6YzYKw8+S06"
        "Ibn6IeTRVi7u069o+r65q97V40/Jp7N7Hs1WrVq3Fyn8WqYtTV2Z74iqInieYjMMAAAAAABRdzbP0rd2Pbs6pixkU2pmq3V2ppqo"
        "mfHiYVoYsuLHnpOPLWLVnvE9Yd6ZL4rRek8THnCOrvQba1yeabeXb9lOTP7+Xnu+T9tuuI83f1C1Pri9TV+2lJohrbFtdu+nr9En"
        "G7a+P+Nb6sSt3dKrnS7Lqx7M3MjTcm7Xds5NfjNUzzNNXqmPthb8d8xz4Mw9waBhbk0q/gZ9rz2PdjvjwmmfRVE+iY9EoE1foRuL"
        "DzLlOB831DG5+hd87Furj9KmfT7peZb/AOjOpw6ic+jrN6W8o6zE/rMe6fr75v21+kOPVU8OtvEZI856RPx+f+oQpsX6GkX7H5jL"
        "vW+P6XP70z9IM7i/qOHM/hU03qY9sfRn9sI9udOtf2BmalGsYU41jLypvY9ymqK6KomO+OY7onn0Lh6eZ3zHdmFzPFN7tWZ/pR3f"
        "bEILFe2k3itskTEzMc89PxR8fjKzbrbFrsGXJhtFonrEx1j3psAepvMgAACe4AfduzcvTxbt11z+jTMvbZ0LOveFiaI9dcxDvXHe"
        "/wCGJl0tkpT8U8KeK7Z2nfq/zl6ij2UxMvdY2ti0f5yu5dn38R9jbros1vLhrW1mGvnytR22ca9kTxatV3P5NMyvaxpOHj/gY9ET"
        "65jmfteqKYiOI7obdNun+uzVtr//AC1WdZ25m3e+qim1H6dX/JUbG0qI4m9kVVeyiOFwcOW7TQ4a945attZlt2nh4cbRcTF4mixT"
        "NUfjVfSn7XtiOPByNytK0jiscNS1ptPNp5AHd1AAAAAAAAAAAAAAAAAAAAAAAAHXfsW8mzXau0U3LVcTTVRXHMVRPjEx6YdgCGt2"
        "9FsrBvV5u2K4m3M81addr47P/t1T+yfrWJf1nUtBuzZ1LEycG5Hov25pj4T4T8GUD4uWqLtE0V0xXTPjTVHMAxfq3z24imm7FUz6"
        "KZ5lVNH2rufedyn5vhXMPFq8crMibdER7Invq+EfFkNZ07Ex6+3axrNur8qi3ET9kPQC1dj9OtO2VYmu3zlajcji7m3Y+lVHqpj8"
        "Wn2R8eV1gAAAAAtHfXTfT962ou1TOHqVuOLWZbjv4/Jqj8an2ej0Su4Bjdq+2dz7MuVRlYNzJxqZ7srEibluY9c8d9PxhTqd8Rbi"
        "aarsUz6YmeJZQ8PPd03Ev19u7i2blf5VdumZ/YDGjH1fU9w3fM6bh5Odcn0WLc1R8Z8I+Mr+2h0Wv5V+jN3PXTNMTzTp1qrmJ/8A"
        "cqjx/kx8Z9CYKLdFuiKaKYppjwimOIfQPi1aos26bdumKKKYimmmmOIiI8IiH2AAAAAAAAAAAPnsx7frOzHt+uX0AAAAAAAAAAAA"
        "AAA8upabi6th3cXMsUZONdjiu1cpiYlCO7+ieboeZTqe3O1mWLVcXfmlVX32jiefoz+NH2+9PDiY5jhDbltOl3SsRnr7UdrR0mPz"
        "/aeiS0W4ajQWmcM9J7xPaUf2cXIv0U1RjXomuIq4m3MTHL029Fzbs92PXH8riP2r34OO92rt1I/FaXM6+89qwtK1tbMr/Cm3b99X"
        "P7HrtbR/OZM+6mlcY2K6HDXy5YLavLPnwo9rbGHb47UXLv8AKq/5PbZ0nEsfgY9uJ9c08z9r1jZrhx0/DWGC2XJbvaXFNMUxxEcR"
        "6ocgzMQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD/2Q=="
    ),
    "4_2.jpg": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAMCAgMCAgMDAwMEAwMEBQgFBQQEBQoHBwYIDAoMDAsKCwsNDhIQDQ4RDgsLEBYQERMU"
        "FRUVDA8XGBYUGBIUFRT/2wBDAQMEBAUEBQkFBQkUDQsNFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQU"
        "FBQUFBQUFBT/wAARCALQAtADASIAAhEBAxEB/8QAHgABAAEEAwEBAAAAAAAAAAAAAAgEBQcJAQMGAgr/xABTEAEAAQMDAQQFBgoF"
        "BwoHAQAAAQIDBAUGEQcIEiExCRNBUWEUIkJxgZEZMjhSU3WVobHDFSMz4uMWJGKCkqLBJTRDY3KTssLR4RcYNUSDs/Dx/8QAHAEB"
        "AAEFAQEAAAAAAAAAAAAAAAcCAwUGCAEE/8QAOREBAAECAwYEBQMCBAcAAAAAAAECAwQFEQYSITFBUWFxgZEHEyKhsRRCwdHwIzJy"
        "4RUkUoKSwtL/2gAMAwEAAhEDEQA/ANqYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAOrIyLeLYuXr1ym1at0zVVXXP"
        "FNMR5zM+x5MxEay9iNeEOyZ4Uufq2Hpdib2Zk2cW1H071yKI++WHN89eq4uXMPbkUzET3atQu08/93TP8Z+5h/U9VzdZyZyM/KvZ"
        "l+fp3q5qn7Pd9iJM6+IuAwFc2cDT86qOuulMevHX0jTxbrl+y2JxVMXMRPy6Z6c59unr7JMZXWXaOJXNE6tTemP0Fqu5H3xHDv0z"
        "qxtXVrtNqzq9mi5VPEU5EVWuftqiIRWJ8Y4nxj3NCp+J+axXrVZt7vbSrX33p/DZZ2Qwc06Rcq178Pxp/KalF6m5TFVMxVTMcxMT"
        "zEuxFXY3UzVdk5Fuii5Vl6bz8/Du1eHHvon6M/uSU21uXC3VpdrPwLvrbFfhMT4VUVe2mqPZMJi2c2rwe0VE02/ouxzpnn5xPWPx"
        "1hoea5NiMrq1r+qieVUfie0rsA3dgAHHIORxzHvcgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAA+aqop80curvUu5ufPu6Vp92adHsV8VVUz/zmuJ8Zn/RifKPb5+5lDrRuivbm0LlqxX3MvPn5NbmJ8aaZj59"
        "X3eH2oy+Xl5IH+I20VyzMZPhqtNY1rmO08qfXnPeNI5apH2Vyui5rjr0a6TpT/M/xHq5Ac+JOAAHq+nO+r2xtbi9VVVVpt+YpyrU"
        "eMd38+I99P745h5Qfdgcbfy7E0YrDVaV0zrH99p5S+fEYe3irVVm7GtMppYmRay8a1fs103LNymK6K6Z5iqmY5iY+uHbNURDD/Z1"
        "3bVn6Dm6BkV96/pNyPU96fGcevxp/wBmeY+rh9dZeptekU16Hpd2aM2un/Ob9E+NmmfoxPsqmPb7I+t15O0+DtZLRnN2dKao5dZq"
        "5bseOsT6RqhCcnxE5hVl9HGYnn007+Wn9F2351o07a925hYFEanqVHhXTTVxatT7qqvbPwj9zEuqdY916nXM06l8itzPhbxLdNER"
        "9s8z+94oc4Zvtpm+a3ZmLs26OlNMzHvMcZ9fSISngdn8Dg6IiaIrq71Rr9uUPUWeqG67FyK6ddy6pj2VzTVH3TD1m3+0Bq+Fcpo1"
        "XFs6jY9tdqPVXI/8s/dDFYxWE2lzjBVxXZxVflMzVHtVrD7b+UYDEU7tdmn0jSfeNEt9p750jeWNNzTsmKrlMc3Me5Hdu2/rp93x"
        "jmHoImJQw07UcrSc21l4V+vFybU80Xbc8TH/AKx8JSR6X9TbG9cScbJiixrFmnm5bp8KbtP59P8Axj2fUn/ZTbe1ndUYPGRFF7p2"
        "q8u0+Ht2RnnWz1eXxN+xO9b+8efh4vfjiPFylZpoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAjV2/O09q3ZV6Gf5S6Bp9"
        "jO13Uc+3peFXl0TXYx666K65u10xMd7im3PFPMczMc+ETEyVeN6t9IdqdctjZ+0d56VRq+h5nE12aqpoqorpnmm5RXTMTRXTPlMT"
        "748pmAagNgemS6y7bv8Ad3Jpe3d3YszzV6zFqwr/AB7qa7U92PtolKLpx6aPpjuD1VneG1de2lkVcd69i9zUMan3zM09y591ErJ1"
        "I9Cfs3U4vXtkb91fQrk/OoxtZxreda593eo9XVEfGe8i11H9EX142XN67o2Jo+9cWjxpnSM+LV6Y+Nu/FHj8ImQbZ+nHbM6J9V/V"
        "Ubb6k6Dk5NyImnDy8n5HkTPui1eiiqZ+qJZkt3qL1umuiuK6Ko5iqmeYmPfEvzJ7/wCiPUHpXfrtbv2Zru3e5PHrNR0+5atz/wBm"
        "uY7s/XEqrp52g+pfSa5bnaG+de0C3R5WMLULkWJ+u1MzRP2wD9Mw0e9M/TAdb9oXMezuOnRN8YdPEXPl+J8lyKo+F2z3aYn4zRU3"
        "HdGeqWm9a+lm2N8aTZu42BrmDbzKMe/+PZmfCq3VMeEzTVFVPMeE8cg9oAAAAAAAAAAAAAAAAAAAAAAADAvaOy66ta0bG5nuW8e5"
        "d4+M1RH/AJWIWZ+0dptUZGi6hEc0TTcx6p90+FUf+Zhhx/txTXTtBid/rNOnluxonHZ2aZyy1u+PvrIA0RsjoxcqMj1lPHduW6u7"
        "VT7vj9TvWrU4qwcq3m245j8S7THtj2LnbrpuUU10z3qao5iferqjTSY5SrmNIiYfQChQuGzd73On28KtRoom78owbuP6uPKuvzt8"
        "/DvRTz8OVJl5V7Oyr2TkXJu5F6ubly5V51VTPMytWRbi/rGNHn6qia5+/wAFwZK9jb1zC2sJVV9FEzMR4zpr+Fr9PbouzfiPqqiI"
        "mfCNdABjV0FPay6b2TXatx3qbcfPr9kT7lQ9mJjm9mNBV6Rq2VoWqY2oYVybWTj1xXRV7PjE++JjwmPipBXbuV2q4uW50qidYntM"
        "KK6KblM0VxrEphbW3BY3PoGFqdieKMi33pomfGiryqp+yYmF2Yj7PGoV39u6liVTM04+VFVPPsiunmf3xP3suO2MgzCrNcssYyvn"
        "VTGvnHCfvEufsywsYLF3MPHKmeHlzj7ADPsaAAAAAAAAMT9qHtA6b2ZejGub81HDr1OcPuWcXT7dfcnJyLlXdt0d7ie7HPMzVxPF"
        "NM8RM8QywhH6X/8AJBvfr7A/mAhpl+ml6zXMm7Vj7Y2XZsTVM0W68TKrmmn2RNXyiOfr4gxPTS9ZreVaqyNsbLv2Iqia7dGJlUTV"
        "T7Yir5RPH18S1/AP0odl7tAab2mujOh7807Dr0yrM9ZZytPuV9+cbIt1d25R3uI70c8TFXEc01RzETzDLCEfogfyQbH6+z/5abgA"
        "AAAAAAAAAAAAAAAAAAAAAAAAADiY5JniEM+2v6R/anZpxszbO2fk+6upHd7vyGK+cXTZmPCrKqpn8b2xapnvT9KaYmJkM29pbtK9"
        "PuzXsW9rG+M63V6+iqjD0W1FN3K1CuPoW7c+Ex5c1VcU0+2fKJ0HdpLrtHaC6j5W47G09C2bg8TbxtM0PCt2Ypo55716ummJvXJ9"
        "tc/ZEQ891F6k706/9Qb+vbm1LO3NuXU7tNqjmma6pmZ4os2bdMcU08zxTRRHHw5bJuxF6KGjFnB3t1uwqbt3im9hbOqnmmj2xVmz"
        "HnP/AFMeH58z40gjT2KvRzbt7TeVi7i1/wCUbV6cxV3p1Ou3xkahET40YtNXnHsm7PzY9nemJhvE2LsjRum+ztG2vt/DpwNF0jFt"
        "4eJj0zM9y3RHEczPjM+2ZnxmZmZXjExLODjWcfHtUWLFmim3btWqYpoopiOIppiPCIiPCIh3AAAAAAAAAAAAAAAAAAAAAAAAA8v1"
        "H2v/AJX7UzMCjj5TERdx5n2XKfGPv8Y+1FCuiq3XVRXTNFdMzTVTVHExMecSmrzEsD9cun3yG9d3JgW5+T1zzm0UR/Zz+l490+33"
        "eftlC3xE2drxtqnNMNTrXbjSqI5zTzif+3r4T4N+2WzSnD3Jwd2fpqnh59vX8+bEI4iYmImJ5ifa5c2pXfF61TftVW645pqjiYWv"
        "Sr1WHk14F6fKebcz7V3W3WsOq7apyLXhes+Mce2F2if2z1XKZ/bPVchTafmRnY1NyOIq8qo90qlbmJidJUTGnBQ4n9ZqGZc/N7tu"
        "Psjn/irlHpkc279ftrvVz+/hWKq+b2rmLbqWdX6ynExvHIr85j6MO3U8+MGz83516vwop/4vnSsCca3N27PeyLnjVM+cfBVTEUxv"
        "SrpjSN6VRh4lGFYptUePHnPvn3u8FuZ14ytzxAVOmabkavqGPhYtE3MnIuRbt0x75/4R5/YqooquVRRRGszwiPFRVVFFM1VTpEM8"
        "dnrTZxdrZuZVHE5WVPd+NNERH8ZqZXWvbOiWduaDg6bY8beNaijvcfjT7avtnmftXR23kWXzleWWMHVzopjXz5z95lz5mOJ/WYu5"
        "fjlVPDy6fYAZ1jwAAAAAAABCP0v/AOSDe/X2B/MTcQj9L/8Akg3v19gfzAaMwAbzPRAfkg2f19n/AMtNxCP0QH5INn9fZ/8ALTcA"
        "AAAAAAAAAAAAAAAABxMxAOR5zdfUjaexLFV7cm5tH2/apjvTXqefax44/wBeqGAd8eku7O+xorpudQMfWsinmPUaHi3szvfVXTT3"
        "P94EoRrb3z6bLYmmzet7T2Br2uVxzFF3VMmzg25n38U+tq4+547pN6ZzWdz9VNF0ndWxNL0/a+pZdvErv6bk3a8rE9ZVFMXJmv5t"
        "ymJmJmIimeOePHwkNqo4pnmHICm1HUsTR8HIzc/Js4WFj26rt7IyLkW7dqimOaqqqpmIpiI8ZmfB4zrP1w2Z0A2Vk7o3trNnSNNt"
        "c026avnXsm5xzFqzbjxrrn3R5eczEcy0idsz0g+8+1Tn3dGwfXbX6e27nNnRLNz+sy+J+bcyq4/Hq9sUR8yn4zHeBJPtveldu6pG"
        "dsnolmXMbF5qs5m8aYmm5djymnDifGmP+unxn6ER4VTr46T9H97doXftnbu0dJyde1vMrm5eucz3LVMz869fuz4UUxM8zVVPjPvm"
        "Yhlvsf8AYT3z2sNat5eNbq0DY9i93M3ceVamaJ4/Gt49Ph6259U92n6Ux4RO8LoD2dNjdmvZVvbeydJpwrE8V5Wbd4rys25Ef2l6"
        "5xzVPnxHhTTzxTEQDCnYv9Hhs/stYVjW9T9RunqHco/rdZu2/wCqwuY8beJRP4seybk/Pq8fxYnupceTkAAAAAAAAAAAAAAAAAAA"
        "AAAAB05V+jFs13btdNu1RTNVddU8RTERzMy8mYpjWTnwhxl5tnBsXL+Rdos2bcd6u5cqimmmPfMyxfuTtAaVp9yqzpWLc1SuP+mm"
        "fV2vsmY5n7mM+pfUfJ3tqVdqzcrtaPaq4s2eePWTH06vjPsj2fW8U562i+It/wCdVhsn0imOG/MazP8ApieER4zrr4JPyrZa38uL"
        "uO1mZ/by0857sl5fX/cd6qfUWMDGp90Wqq5++alFX1x3Xcoqpqu4F2mqOJpu4kTTMe2JjmHgRGtW1eeV1b04uv34e3JtlOS5dTGk"
        "WKfZR597JjUbuTj4OPj4tye9OJiVVRRRPt7kVTMxHw5mHNnUrF6ruTVNq5+Zcjuyq3Xex7WRT3btumuPjDXLl2b1U13I4z24fbkz"
        "dMUxEU9nYKGMW/h/82uest/obs8/dV7HdYzaL1U0VRNq7Eczbr8J+uPfC1u9Y4vdOsLZP/Iupe7Fv/7v/wDn8F5qu0Ucd+umjny7"
        "1URywz1C6o5GpZF3TdD+bjWquK82I5qrqjz7k+yPj5yxrk2szJrm5fquX6586q6+9P75bTh8juYiiK71W7M+s+vZsljJruIoi5cn"
        "d19ZSo06OMWJ486655/1pdmVk0Yliq7cn5sez2zPuRg0TdmsbZyIrws29ZiJ8bNczVbq+E0z4M1bL3VT1DtxXdppsXMWI9dj0zzE"
        "zP0o9vE/u8ny47KLmE/xZnWju+XGZXcwv+JM6093pdNxa8u98uyI+dP9nT7o967Ouu9asRHfrotxHsmqIdFWrYlM8evpqn/RiZ/g"
        "wNW9XOujDTrVOqrFF/TGL+fV/wB3V/6Oi/rluJiizTNddU8RNfzKY+uZexbrqnSIN2rsuN69Rj25ruVRRTHtln3oh05vaRj/ANPa"
        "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"
        "bUo0bQNRz5nicfHuXIn4xTPH7+EOo548fGfOfrSp6t1zb6da3NM8T6mI+yaqYn+KK8+bnH4o36qsbh7HSKJn1mdP/VKmx1uIw925"
        "1mYj2j/cAQmkFa8mPWa7jU+yi3NX8V0UNFnvaxduceFNqmnn65n/ANFcuVzyjwV1TroALah6rpj00w+oOk7jw4u/IdUwMm3ew8ym"
        "Oe7FdM80VR7aZmmPjHnHtibBrWg6rtXUP6P1rDqw8r6Ffnavx+dbq8p+rzj3Mq9mvEmNQ3Pf8e7VRjUcfH+sZp1bRcLXcKvEz8Sz"
        "l49fjNq9RFUc+/4T8YT7l+x+G2iyDDYmmfl3tJje6VaVTEb0fbXn5o7xu0F7Lczu2ao37fDh1jWmNdJ/j8IbDPu4Oz5pmZVVc0rM"
        "vadXPj6q5Hrbf2eMVR98vG5fZ/3LYrmLN3ByafZMXaqJn7JpR9jdh89wdUx8jfjvTMTE+nP3iGwYfaLLcRGvzN2e08P9vuxo+rVq"
        "u/dotWqKrl2uqKaKKI5qqmfKIj2yyZp/Z93DkXI+VZGFh2/bMV1XJ+6Ij+LKmyOlWkbKmL9umrN1Hjicu/Ec0+/ux5U/x+L7cp2C"
        "zfMLsRiLfybfWaufpTzmfaPF8+N2lwOGon5VW/V0iOXrPJb+knTj/I/T6s3OoidWyqYiuPP1NHn3In3++fs9jIziIiI8nLp/Lcuw"
        "+VYWjCYWnSmn3nvM+M9UQ4rFXcZeqv3p1qkAZN8gAAAAAAAAhH6X/wDJBvfr7A/mJuMT9qHs/ab2m+jGubD1HMr0ycz1d7Fz7dHf"
        "nGyLdXet193mO9HPMTTzHNNU8TE8SD8142A5foWus1vKu04+59l37EVTFFyvLyqJqp9kzT8nnj6uZMT0LXWa5lWqcjc+y7Niaoiu"
        "5Rl5Vc00+2Yp+Txz9XMAmX6IH8kGx+vs/wDlpuMT9l7s/wCm9mXozoew9OzK9Tqw/WXsrULlHcnJyLlXeuV93me7HPERTzPFNMcz"
        "M8yywAAAAAAAAAAAIadtP0ke3eyluOxtHTdBr3fvCqxRk5GN8q+TY+Fbr8aPWV92qZrqjxiiI8ImJmY5iJuvYo9ITtvtc5WfoF7R"
        "69qbywbE5VWm15MZFnJsRMU1XLNzu0zM0zVT3qZiJjvRMTMc8BLZBj0lvbk/+Xrac7F2fmxT1D1zHmqrJtTzOk4lXMeu+F2viYoj"
        "2cTXPlTzOdrN9IR6N/qB15603OoWwMvTs+nU8axYztO1DK+T12LlqiLcV0VTE01UTTTTzHhMTE+cT4BqOqvTk5M3L9yuZrq71dc/"
        "OqnmfGfGfGfOfi2X9B/Sd9IezR0v0zZeyul+4b+NjR6zJzMvMxrV7OyKojv37s0xV86riOI8qYiKY8IYvwfQ7de8uY9bd2phxPn6"
        "7Va6uP8AYtS9Lp3oVeruRETl7u2bie+Kb+Vc/hZgGVNR9OLiRTPyHpDfqn2Tkbgpj/w48s89i30lGjdq/emZs7UNq3Nobjpx68vD"
        "oozfldjKt0cd+mKu5RNNcRPPHExMRPjHHCKeF6EXetfHyvqVoFj3+owMi5/GaUqOxR6NfSuynvPK3lqu6at2bkqxq8PEm1h/JcfF"
        "t18d+qImuqqquYju8zMRETPhPPMBNYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFh31pdetbQ1fBtx3rl7GriiPfVEcx++"
        "EROefHjhNev2IydXNi3Np6/cyrFuf6Mza5uWqqY8Ldc+NVufd74+H1IM+JuU3L1q1mVqNYo+mrwiZ1ifLXWPWEh7I46i3XXhK503"
        "uMecc4/vs8IA53SkAAArNH0nJ13VMXT8SnvZGTXFuj4c+cz8IjmZ+pct267tdNu3GtUzpEd5lTXXTRTNdU6RDPvZ+0mcLZ1/Mqp4"
        "qzcmqumffTTEUx++KmT1v0HSbGhaRiafjxxZxrVNumffxHn9vn9q4O3clwH/AAvLrGDnnRTET59fvq57x+J/WYq5f/6pn26fYAZp"
        "8AAAAAAAAAAAAAAAAAAAAAAAAAAAACzbs3loOw9FvaxuTWtP0DSrMxFzN1PJox7NMz5RNdcxHM+yFRoG4dK3Zo2Lq2i6liavpeVR"
        "37Gbg36b1m7T5c010zMTHPPlKGPpR+y71C7SOwto1bAop1XI0HMv3snQqsiizOVF2immm7RNcxRNdvu1RxMxPFyrj3T6/wBG12eN"
        "7dm/oJkaFvq7TZ1bUNUu6jRpVu/Tep0+3Vbt0ermqmZp70zRNUxTMxHPnzyCCnpT+yVv6x191fqXomhahuLa+4rePXcyNOsV5FWD"
        "ft2aLNVu7TRE1U0zFumqmrjuz3pjnmHpfRL9lHfuj9XrnVDceiZ+29vafgX8XD/pGxVYu5967EUT3LdURVNumnvTNUxxM92I58eN"
        "usxyRHAOQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFBrOi4mv6fewc6xTkYt2OKqKv4x7pj2SrxbuW6LtE27kax"
        "PCYnlMKqapomKqZ0mEcN7dEtV0G7cyNJpr1TT/OKKY5v24900/S+uPuY3roqtXKrddM0XKZ4miqOJj64TW45WrVtq6Rr0f8AKOnY"
        "2ZPHHeu2omr7/NC+b/DTDYmubuW3Pl6/tnjT6Tzj7t9wO1t61TFGLo3/ABjhPr0n7IeiT97optC9Vz/Rk2/hbv3KY/8AE7MXo3tH"
        "EriqNIpuz/112uuPumWnx8Mc3mrSbtvTvrV/8s7O1+C01iirXyj+qNGk6Pna7mU4un4t3MyKp/EtU88fGZ8oj4ykR0s6W0bKtTnZ"
        "3cv6vep7s1U+NNimfo0z7Zn2z/8A0+4wNJw9KsRYwsaziWY+hZtxRH3QrEmbN7C4XJLsYu/X827HLhpTT5R1nxn0iGpZttFezGib"
        "Nunconn3nz8PAASg1AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAB/9k="
    ),
    "5_2.jpg": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAMCAgMCAgMDAwMEAwMEBQgFBQQEBQoHBwYIDAoMDAsKCwsNDhIQDQ4RDgsLEBYQERMU"
        "FRUVDA8XGBYUGBIUFRT/2wBDAQMEBAUEBQkFBQkUDQsNFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQU"
        "FBQUFBQUFBT/wAARCALQAtADASIAAhEBAxEB/8QAHgABAAICAwEBAQAAAAAAAAAAAAYHBQgBBAkDAgr/xABTEAACAgECBAQCBgUH"
        "CAcGBwEAAQIDBAURBhIhMQcTQVEiYQgUMnGBkQkjQlKhFRk3U7G0wTNicnV2ldHhFhckguLj8CVDVmOSlERUc4Oi1PHS/8QAHAEB"
        "AAICAwEAAAAAAAAAAAAAAAUGBAcBAgMI/8QAOhEAAgEDAgQDBQcDAwUBAAAAAAECAwQRBSESMUFRBmFxEyKBkaEUMrHB0eHwFSNC"
        "B1LxFjNigqJy/9oADAMBAAIRAxEAPwD1TAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB"
        "xuNwDkAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAjXHfiFoXh1o/8AKGt5scatvlqqjFztul+7XBdZP+C9WjjxG48wPDbgzVeIdRTlj4VTkqovaV03"
        "0hXH5yk0vxNDbuL+IfEvirL1vX5xuypNQrr6xrprbbVda33UVt97fV9TBublUMRW7ZdPDvh2WsuVarLhow5vq32X5voX7qn0muJt"
        "WsnbpGi4ei6a21XfqMpX3zXvyRcYx/NmGo+khxrhXJTzNGz5SafkX4rp3i/aUZkEqwZ5k95zk5bcu8XskvbbsZaHDDjQ5X0KcH67"
        "J9PTch5V60nniZsuOk6RQjwOhHHzfze/1Rc3Bf0oNM1SyGPxFgT0K3s8qE/Nxm9/V7c0fxTXzLsws2jUMWrIxrq8ii2PPXbVJSjO"
        "L7NNdGjSl6HDGr5YVL6u11il0M7wD4hal4TZtao5s3hayf8A2nAbbnVu+tlW/Zr1j2f39TKo30ovFXl3Krqnha3rRdXTPdl/tbyn"
        "6N7p+Tbz3Rtzl5lGDj2X5F0KKK4uc7LJKMYpd22+yKH40+ks55l2DwjiQyo1vlnqeSm69/8A5cOnN97aXyZWHjF4z5XiZlywNPlb"
        "icN1T2jW94zypJ/amvbftH09evbD6FpcdPqr86zlm+u0ey+SOlxfuUuCjy7/AKHtpXhSnbUVc6kszfKHRf8A67vy5LrkmmTxhxRx"
        "DBLK1nKktt5frXWt3/mw2R9dJztfwsiM8TWsuM13jHJm0/wbOjp0llXOPLJx92iz+HI4FdFNNdChPtvypvd/Mx6alUeeIzL2pStI"
        "cMaSx2wsGQ4Y8VM/TnTj8RUOcLPsZUF8W3zS7/2lq4eZRn41d+PbG6mxc0Zwe6aKY4xw5QwJqSj5XeLXXqu51/CfjO3ROIK9EyZ8"
        "+BmP9VKUv8na+34S7ffsSdK4cJ+zqPJSbvTIXNCV1bRw1u0uWPLz8i9gcJ7nJKFOAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAOH0PllZNWLRO26yNVUIuUpze"
        "0Yr3b9AOeyNO/picZW8QeI+j8G15Pl6ZpWNHUsurfZW5NjapTXryQjKS+c0V1oOBXGmOXGcVCzpFb/utrd/LufTxRzcXiXx0421L"
        "zHlY119VFMnulKFdMEtk/Tff7+5HdazasXEhhwe7ilFwS6cq/wCZVrqpmUpef4H0zoll7Cwt7eCx7qb9ZLLz8X9MFp6A4ZNLlVJS"
        "j25l2T+RY+n4ddmJXJrmcop7yKM4M1q+u6mlWJY9EXzV7d9+q6/+uxZeHxLbCVcVdzRit+RR6P5MUJprLIvVbOqp4iySrR6cZWtt"
        "PmfZ9iD8RcOZWLc50p3UXyfwwX2H32fsvmSyWrx1CCnKPLJ9FDffb5nNnNfBKUt4+x2q8LWCHt6ta3lxS+OSFYeivGhFyhHm269P"
        "xP0qlKe0E4crf2upJc7E+FRrXfv9x01GMFsukfXYwXzwiVV05riZ9NCoVU+ZpuS6Ldkto1b6i42Vz5Zrt82RSi1Uzez6v07fiMvL"
        "551tyfKn6GVSnwoi69D7RP3uRZuparVrHD0mtlZCUVZH1T/5plZ6nbZo8K81brIpm7K+V9UoNNM+1OuQocmm3Hl2a36v23/iRXU9"
        "cyNSx8itre5qSrSXbmW238P4nNarnfqdbDT5Um4/45/E3RwcmOZiU3w35bYRmt/Zrf8AxPudPR8aWHpeJRJ7yqphW381FI7haVy3"
        "NKySTaXIAA5OoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAOnq2rYmh6dfnZ2RDGxaY81ltj2UV/wCvQ4bxuztGLk1GKy2ds4ctmUbqvjHqXEdtj0lT0vS4vljdJJ32/wD/"
        "AD9y6/MjFtWqZU3ddmZl275nzZdje/4y6GFK7in7qyWel4fryX9+Sg+3N/z4mzLfQ1/8SuNrOMeIZaThXf8AsnDs5Zcva6xd5P3S"
        "6pfPqYK/iziHQKZyxNWzoOe8XGyzzYLdd9pb7fgR3hauyi6yyc+aH2W37mNVufaJQSx3LHpehfYpSuqslLC9316v9CqPFDTbsbxN"
        "1GGP0+s0V5an3X2FCUfzh/Eh+oZ07MlO+vkoklypLrv7Nl1eKGhqcadb5XO3DlKMowXeqe27f3NJ/iyrtawKsqpzhJb786kv7PzI"
        "evF4yjcGkXUJ0oRfNLHy/Yx/Dufbg3z55y8uLfIl+17FhYXEsIY0HF7vZdCrHkW4GVLng40x6xm+0/mmZzTdWTceblUevRsx6Usb"
        "Erd28avvNFqaPxJe1tKqLfePxdl6k20zMrz6lNzUIbbyZTukah+tjPm3j7bk0wc21OEVY+RNNqPRf8zJbKdfWS5x2JtkShvJxkpQ"
        "7ppbdDExtWVa3Xyxgt+u3cxl2XZdJ9Wn22Uux99Nh5dkFW+m+8tuyPB7siY0PZxy3uZKuhSTUofj6sw+r5DonKC+OSXXYz+TNQg5"
        "wknL2Itr9Uo0c8ZNWWen9v4HdvCO9r789zCZerXVyfLvOT6bxfUkPhfw7fxTxxomLOtuqVyyr1L+qh16r58qX/eRDsbJ8222e8Yw"
        "ivte5bXgjxLVwVTlallaXbk5OZtCucbUpQoT36KX7z6912RzScHUXtHhEjq8qltZVFQjmbWF8f0W5tHH5n6MDwtxnpXFlE54GRvZ"
        "D7dFq5LIffH/ABW6M8W+MlNcUXlHzrUpzoycKiw10YAB2PMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA4b2NbfHvjWet8XV8OU2uOBp8ou+MX0sua33fyhF/m37GyMuvQ0c"
        "4lvuyOL+Ib7E/Oeo5DtlF79XOS2/LZEfezcYKK6l68I2kK93OrP/AAW3q+vw3LB4WhRnZVMG0qEtoLsmvZfNky1OinGjCEYpLbfo"
        "/wCBVnCuoKl1Q5kmvjXXsyVriONs5K2yU2/Vp9/kYEJJRLVfWtT2+YvZHZ1Dym93FN9kYmyqNX+Tjyp92jrW6lbGUrLUpbv7Cf8A"
        "YdbVdZ+qUquEeaVi6tfsr1R5ylkyKVCaxFdTr6lkvK+s12frKZxlW632cWtijM3TM7RNQyNOsbnXQ+elv/3lb7ST+XZ/NFtZmfCd"
        "Nig9pNdZe7I/q+JDV6ILzFXfBbwnL39U/k+h57PZ8iyWuaHIrPPUb618PNytNJroYXG1NSz/ACUttpLfbt7Mz+C1LWsvTcqv6tam"
        "5fV5Pqm/VfJ90/Yx+o6G9M1Cd9KrlTOW7ipbOPy+ZiSpODyt0W2jcwkuCWzM9o3nu9+a26oyTfTbdE+x+IoOKjXKKj2Uk+5Uj1m6"
        "qH6lxjS+j/e+87el6nXK2NcZNzjLfZdl17nlKbOJ2irLMi2MTPstzY7tuH7q/wATM1Zqpk5KWyT3lHfbcguHrH1Kpzs2lJrfeL7/"
        "ACPzk61LOhCWPB1pv4uZ9d0Y8qiRETsZVJYS2LEyteUsfano2uu/eJFNR1LIyoyq55SnJONb37fLf3Pjg6hRDFjHLtlK+yXLXCPR"
        "ye/r7HW1C6zIu+rYUYq5fakvs1f8Q6m2TyoWsaMmsfE7ulaVG+yGFVyuuC5sqxvtv6L5v29i2OHaK7KVOcHOS6R6dOX02IFoNNeF"
        "hV0VxfLv8dk38VsvVt+pZHDNsFVGW3Ns9uX3R7UcTlkr2sVZSizt14+Zo2XVn41qoy6m3TZHs36xkvZ+qL44d1qGvaNiZ0FyebDe"
        "UG/syXSS/BlP65GNulztglGVXxx+a9fxI1gcf6/pGnzxNMyFjUym5velTmm0uzfbt7EvQrq1k0+TKDdWE9VpqUMKcXjft/PzNlud"
        "HKe6NesfiTim+MbLdeyIv7Wya2/JJEl0PxK1nSZwjqShqGJ2nZXHayPz+Znwv6cnhpoga2h16azGUZPss/mkXCDqabqVGrYdWVi2"
        "xuosW8ZxO2SSaayiutOLw+YABycAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHElujSDVvpt8TcD+L/F2m5uBja3w1g6rdjV48Uqsimm"
        "EuTeE10k903tJevdG777HjNxtqU14ia/m5UbJSs1TLeTW3s2nfPmXTv09fcwrmcoJOBEahXnQUHB4yz1b8M/HLg3xZxK7OH9Yquy"
        "pQ55aff+qyq1671vq0veO6+ZPk9zxZr1XUOE9dqtx8q7HyKJRtx8nGk4TcftQshJbNPbrumeiH0QvpQR8XOGc7SuJMqmvibRqvOu"
        "yJyjCOVi+l7XRKUe09unVPpvsuKFx7TaR2tb5V5ezmsSNlz8K2EnJKSfK9nt6M161z6bHB+mTuyMXR9d1XRKL/Is1jGxYxxpS9eR"
        "zknNbeyNU6/pKT4c4H8X6sLUcpatxRqMLdPyVzNquy2zzpf/AC5eU4pbv1SX2THralRpTjBPOc/RZ+vIuENGvXOnCpTceNpJvu+/"
        "bubl8TfS48OuHNbytM/lDL1W7Ebjk2aVhzyKqWns+aa6Pb15d/UsHgHxL4a8TtI/lLhrVqdTxk1GxV7xnVLbflnB7Si/vR4/6d4h"
        "6vo2jZ+i4mfdjYWZOMsnFqlyws2Xwpvbdpe2+3yLN+h94mZXA3jzoUJ5deNp+qOzE1B228lXkuDkpyb6fDJRe/yfuYtLUpSqKM1s"
        "/oX2/wDBlKhZzq0Zvjis9+LC32wsPtuz1bBSk/pheF1WrvAlxDJRUuV5n1S36sn238zl2239e3zLg07U8bVsOjLw8irLxb4Kyq+i"
        "anCyL7SjJdGn7om4VqdXPBJPHY1ncWVzaJO4pyjnllNZ+Z2wD8zlypt9F7s9G8GGUP4+/TB4O8D536bKz+W+I647y07HsUY0brde"
        "dZ1Ud+/Kk5fJdylPo5/Tv4j8T/Fe7SeIdP02jhvJcaasjDrnCWNdKXLWt5SfPGT3T32a79uhSP0nPBqXEni7xVrmBq0KNGzNRnlT"
        "g6pSsU30k4fsyTfVdem/rsZ7wr8OMTh7C0y+uiVOJFRvqtb2c7ubpKTXVtKKf8Eas1XxjQtoudCfE08YXLZ7+ra/UtNvpftcUlHd"
        "rm/5semaZ+il+E/G7OnVGrUtN+uOEd5XYz5Zte/K+j/DYszhvjLS+KqXPAyFKcft0zXLZD71/iuhb9M8RabquFb1Pef+L2f15/DJ"
        "EXWnXNo37WOy6rdfz1M4DhPc5LKRoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB+ZJvsae+J2jPhHxM4hx8lOGNnzebRJdp"
        "Qs7/AJS5l+BuIVz40eGK8QtBhPEUYa1gt24s30Vi/aqk/RS2XX0aT9zFuKTqw25os/h/UYafd/3XiE1h+XZ/Pn5ZNU9P1WGFd5kf"
        "ifLty/2mWxdclfbFzfMvR9j55nCsoym5Y8sfLrk4TosXLKMvVNe6MJqGPbjRdcEoyTe736vf/gV9qUTdkXRuGSzK1eEK4zcuezfr"
        "Fe23cwGp68ncpOX6uXwrddjEValbjqSm3yLdfEvkYzUs+uxQrly7bN8vruwnk9o20aXmd7J1hRsfR9Hstn3PjKeVdByrn8W/Mod9"
        "/l0MTwvplvEGsWyuslVhUNebZv8AafpGL9/7F95ffCGh4qoh9XrVNSSfNts3/iecq0c8K5mNd3EbSPE1k194jwv5YzMBTonHVY2R"
        "hXkV/C0pSS5H6tN7dPxMtxZwPl8H8Q5Gja5RLE1GEXKKfWu+G+3mQfrF/Lt2ezNitZ4OhcsPPsx652YtsMii2dalyzjJSW+/XbdL"
        "oWHZpGg+OPCH1XXcOH1qh7TdEtrcW1rpOufdbrr7Ps09jKt4qo3B7PoVq58SO39nUUM091LD3T6NeXl9e/n3rOhxxo8tc3Bc20en"
        "2WdCmlafJXxb37z3e+/3F0+Nv0eOJOBMPIyqHPV9GguZahj1tzqin2ugt3H/AElvH/R7FCtXqU1K5XR7fB1/9Iw7mnwPDWGbI0m9"
        "pX1BVqNRSj5fn2fqSzA1SWTKG8JeXW0tn03+RNqKsWGMrOVx6bqMXtFPb3IZwhoeXh5LuyqZ286jCnFj8cpS36dPf5F+cJfRy4j4"
        "vot1PihS0HSaqpW04Fcv+1XyUW1zekI/f1+S7mDSt6lV+6smJq+r2tlj2k+FfV+SXUpzN1J5Duli8ihXspWz7bvso+7Mno2TTTjQ"
        "rrslba/25r4pfNnOXhY1WiYdVNaqW8ZRrT3fVPru+/dGOxn9UzYS2a3bW+3REdKTyZjftY4XQsLTL6KK41ZE3GMEtuVb7t90TPhn"
        "Lpsm5qbr36bMrDTrXbNSfq+rkyX4dEZVcm/VtMzaNTG5Wb63TTTfMnGbnefJKMt4L092fOquNjTk1Bt9E+yOjpMv+zLdpqPY7F1v"
        "T4mm38uiM/izuVbg4HwR6Hag1GzzG+dLpFN9H95NMPS6L9O5oUqN8Y9Xv3ZA8C1WZEYyg5qXpv0XzZN9P1uOHh2RnFubW0Uvfr13"
        "PWk1l5Im+U8JQ5mS8LtYhi61fpkJPyb+aah6RsXfb71v+SLVNd+Cs1X+IWjU48lPfIlNuPqlCe7/ACNh12Jywnx0muzKlrlBUbiL"
        "/wByT/FfkcgAkiugAAAAAAAAAAAAAAAAAAAAAAAAAAA4ckk92kY3iLiDB4X0fJ1PUblRiY8Oecn3fskvVt9EjUzxE8atb8Qb7aKL"
        "JaXoSeyx658srPbzJrv77Lp95Vtc8Q2uhwXtfem+UVz9X2X8RYNJ0W51eb9ntBc5Pl8O78vng2T4g8XeE+HLJ1ZmuYzvh3ox27pp"
        "+20d9vxPNjxp8MrtU8TeI9Y4ZnHJ0TNzZ5ePXLamxKz4rIOMvaTkvmtiVZHiTrtuvU8O4em76ZCxxuvjjuFc69t/MlbsuZ79FHrv"
        "sSFTlYuWzli++7W/5mrL/wAa6jxQ4YQUWs43b38+L8l6Fyo+CtM1GnKFWU24PGVtv5Zj+q8zWHX9N1DTdPVGbjX4eVib+Sr1/laU"
        "93FP15Xu+j7Mwmg8RZWFZfZRl24jyMedN0qpuHPVJrmg9u6aXVG1GoYkMiiVV0KsiiXSUJR5ot/c+xrP4r8DS4DyZZ2nb26TkNwd"
        "c1u8Wbe6jzez67P8GWPQ/EtLVc2tWPBUfLfZ+Xk/L6lZvPCMvDN7Q1VN1benJOW3vRXRtdUu67brqd6HEWscT4WJo2LkX3YuEpOF"
        "NljVOMpvd8q9Obv0W7MVq3DOu8NV22Txo3xk1KzFsUq5WQfXZcy7+xkPDHiGvRtNwc7Fb+tQueVGdsU9pxl0k0+jSUVsn7nd4744"
        "yOIrsnMz8mWbmZD5775veU5Psvl2XRduxJ1vvOElyZvP7JQ1i0jLb2UkpJrZ901t8c/QhFtE86qy3TpyyPKS8zFX+Voe32Wu7+9H"
        "78P9Qqzdazqb5xWRVWuSD32rjvtL/Bf/AOkl4H8PtKy8nV9R1TVq9M5afMscuac7p/s11Vx23e63cm+nXqYPP1ael5/NdZzV9Y2N"
        "reezXv32/g+pzJTjBxXvLHx/f6ERRq6jZLirYqRg9+ak4/g317/EsbiLjLK1jStPw8i+EMLTanVj1xgoRr9W9l3lJ92+5sf9CX6R"
        "2kcD8H8VaPxbrEcPTNPvqyNPhPmnY3a5qdVcFu31ipbJdOZ+5qHi8GcQ6vp+RnVRlDDqkoys5W1Hd/Du10W/pu9z8cNaxq3hpq2P"
        "mY04U5sHJ13OMbEpNbcy3W26T6dN09mellVlRqe0T3JTVrO31ax+zxXuvDT5b8+2zfp1PVfgb6Vvhx4g8SQ0HTtZsx9VtfLTRqGN"
        "PG86X7sHJbOXy7syniLxcsjLloOPlLFr5HLMvT67bf5OPze63+88ic7iC363XkvLnK+uzzVkxl8cbObmck+7lv1+8250n6SvBsq8"
        "GrXOKMda7fVW81NTny2uKc1OcY8qe++/UwvEWo6lUtFQsqEpuT97hTfupbrbLWe/bJrW+8O2WlVYV3VxF7JSa+95cs/LmWVrumY+"
        "o15GNKHPTOEq2pdWk0109mRfhSmq/TKsSUFKmMORxl8um38CVY2bj5+NRmYl9eVjX1q6q6malGcX2kmuj3ITw3kfV9ez8ObUZV3z"
        "7v0b3X8GfO01JRkpLDT3XInKSjnK6rn9SQ2Sv4XshbC6y3A3S6P46X8/dEi0jWXRlVZWHfOm2LUq7q3tKP8AyPjVVTl4/kzjGcZp"
        "pxf7S9URSM7OF9RWFc5vDm3KmUnunH2+9HMZzjw1abw1uHGNTMJG23AvGcOKcDltcYahSl51cezX78fk/wCBKt9l3NXuHtfydNzM"
        "fKw7OS+p/C4vdTXrF+6Z1fpIfSv1ngXhbBo4Z0iyjUM+Mo3atkQU6MNrpywX7Vj7rm6L2k+i+ivC3iqnqNBW93LFWP8A9enn3Xx7"
        "41drNh/T814r+3+H7G0uXnY+BS7sm+vHqXey2ajH82Yinj3hrJtVdPEOlW2PtCGdU2/wUjyL1vijV+NLZ53EOs5upWRX62/UMid3"
        "JNv0T6OW3aK6I7Phvw5PxB430HhrFxEo6hnU48lyxlPkck5SlLbso8z6dti7fbm5YjEo/wDUsySUefI9iIyUkmmmn1TRyfLHorxq"
        "K6qoKFVcVGEY9kktkvyPqSxNgAAAAAAAAAAAA6uqaljaNpuXn5l0cfExap33Wy7QhGLlKT+5Js7RDPGn+h/jn/UWf/drADys8Rf0"
        "1HH9vFmcuCeEOHsPhyFko4n8tV35GVZBPpObhbCMW1s+VJ7b7bvuRn+ei8bP/h3gn/7HK/8A7BoJPv8Agv7DgA95/wBH/wDTwn9L"
        "zTte0rXtGxtD4v0SFd90cCcnjZdE24+ZWpNyg4yW0otv7UWn1aW4J44/oTP6cOPf9nI/3qo9jgAAAAAAAAAAAAAcNLqcgAg3H3hp"
        "jcVwnlYzjiaoo7KxraFm3ZT2/t7r5mtvG3DGVw/e461h3aXNvdXy/wAnN/Kf2ZenbqblSey3NV/HXjy/ivjx8P0XR/krSbFGdfdW"
        "5G28pP8A0U+Vez5iH1CVOjT9o+b5eZsDwrc3da4+zR3hFZbfReXx6fgVfPTY2rmjVZuvs227RUvml3MZncI6nkzndj4X1h7bLaW3"
        "9pPcHJxbcvlulGSjsoxfZP2JG0pYT8mbhN+m/wCZW41akt8my6t3Ki0uH5lc8MaQ8PGpxI1uLXSSfo/2n+e5Z2l3PTaISit3tyrf"
        "ojFYuPXVaptrfrvJLr82fqeTJ288nt17b9EjxppxfE3uYF3U+1PGNixtH4mqysa3GyuWK5N03/YffwtzXiceZGKntXkY7g4b9G4v"
        "mjL8nJFZ26v5NyhDq4vq30MrwprOeuK8fM0aMcm+iMsiyh/auphH9ZCPtJp9PmkZ9Gu3Wp56MrV1pvDb1uHZSj8Mo2fcYy6NJmjn"
        "0wOEOFcjjvR9A4R0SjTOLMu6N2pahjOVFEaZRe0Zxg0nJ/b5kk0kur5um7mBmVahi05NFitougrK5rtKLW6f5EJ8S/DnT+O8/h76"
        "3p2Jkxx9SqyMi22uLnKmuE5KG+27i58m67bFmu6TrUnGPMpeg6itKvVXqZwk9k8b4690u3cwP0feAuDdJ4N0rVNC0qEM2VKrvysm"
        "UrshWx6WLnk24/En0jstmi2ZxTW2269Vt3Pjp2nYuk4deLh49WLj1raNVMFGMfuSOxzIyKcOCCiRF5cyu7idaTby3jLy8dFnyNFf"
        "EThWPC3E2Xp0+aMcfMnVGx91CUt4P8YtEU1jAux8mFfJuk25bd9lt1/Hc2U+kjwtDHzsPiJVKVF0Y4+Ruuisj1rf4rdf91GunF2o"
        "Kymiyma3m2k/n3KNd2yo1ZR+R9D6Dfy1G1o1Fu2sP16/zsd3TLq5wrakk+b36fMk89VoxKJeXLnsfdJ/ZKo0yy2+dahOXXq4vvHr"
        "u2Z96jXhY87si6NVMP2rHt+H3mCpuOyROXVknJZZZWja9C/zFGxQh0Wz9fuO5kazCu2Vc5qKjHdp92VLp/En1nfy8LMug1zJxq2W"
        "3vs3v+aJLi53PCHPLkclzctr+J+62MniqRjuiCq6fBSyTnTNZrad6n9no9+m3yZkcnieNuHc4PeezjGPYgNefCmqe3NyR+KT26L5"
        "szvAHDmpeIesRwtMg448JKWXmTi/Loh6b/vTa7RX3vZHpTnObUIc2RdzaUaMJXFZ4jHqy0PAXhWzJ1m/Xbov6tixdGPL96yS+N/c"
        "o9P+98i+DHaDoeJw5pONp2DX5WNRHlivV+7fu29238zIl1tqCt6Sh16mltTvnqF1Ku9lyXov5kAAyiKAAAAAAAAAAAAAAAAAAAAA"
        "AAAOhrevadw1p1uoarnY+m4FOzsycq2NdcN3st5N7dX0MVw34kcLcY3Tp0LiLTNXvgt5VYWXC2aXvyp77GP8ZOBl4k+GPEfDijGV"
        "2bhzjjuW3w3r4qpfLacY9TyQq1rK0nVJTvlkabq+FbKKy6JSqyse2D2+LbZ9H091t36GJXrSpNYWUR1zdO2lHK2Z6AfSf45t1PiL"
        "G4Zx7E8XCStyIJ/bukt4p/KMX+cmU1i4dmW40xi5cz2UI9232Ri9N1/O4k0/E1TVMyWfqGXRXZflTe7snypOTfz2XU78c51yjtNR"
        "S+zyvbr7nyxrd5PUNSrVquccTS8knhL5L5n1Bo9rG102jTpdYp/FrLM1qnDuRpNypzKaq7Eop1VTTS399n39zBWuNTlGPxt+vb8D"
        "sX6i7nKdk52Tkusmur+R0sq+PLu2uq2UfVf8yFqcEpv2awvMl6EakUvaPcwXEevVaDRSp1TulY5RioPbZbb+pX3FWdg8V6Tl4+Rz"
        "PCnBwtjJbTXqnt7p7NGb414g0zJxLKLrn5ylzLyY8zg1/B/NblOzszMjLzFiznDF5VGxuvu9+iSfXfpuXbSNPUoRrPMZxec/HbBr"
        "XX/ENazuattCUalKcWsbNxbWHn4885222Z1dDor06PEFWbZBY9T8uue3X7PPzx9unItvvIlD+V9WwPrOHo+oZFb+OFjp8uttdW3O"
        "Wy26PtuWHofDNuXXZZZlQd0JOP6yCsqi106f53Rb7o6PF+Lr2s15GnX3PEsx4qVr251OPTlc5+kO2yXTr1Ngq+i67bay8Zb5LCxy"
        "Xch/CVXVnCdhZ7pb+894ryTeep0cHXfr2NCWMpWTtW8a4yW7fz9tvUxOZiZ1Gs0ZOXGMoRti7HzKS29uh9eBtPnoFmS86qDvdqnP"
        "dc0LIppx237xb3+/8CT8e8Z28V51ufmOjn5OSKoqjXXCKXSMYxWySJ1xjn3XlM23CpWqwXHHHf4eRnsPjbJWk/ybLKnHE813OlS2"
        "h5jX2tuzfRf4EO4w1JXYLirYVyU4Ptuotvqkl67bnX4I4Y4k401tYWBjO/zVvjqtfrJJR3k3v8KiuvxSaR+Nb4OyLLbYxzE7KJve"
        "ue3JzrdP40+r9n2+ZiU6Dp1E2zMq3dOrRlGlDd/D4/udjiPgHVeFb6cXUmsfPnjwyK6HKMpUqS3g7Ixfwv15Xs/kQnTVqeJDUeF/"
        "5Jw8/P1Oddqzba+e+MI80m6rG0oQk+snsn8O2+26MutclVVdj3SshNdJqT3l89395kuGdQsx9fxsqWLbJTwr8eNnlvkju4yW8tum"
        "/LIs9lqM9OhUlGKezaz3S2+Hkao8X6ar+zjXUnxw6LOGm8Pbf5l0/RF8VY6BwRxDg69fZTg6bkwli1uLnOMpqXPXGK+cV092/csT"
        "E4807iTiPJ1XS6MmmlShVc8iCivM5fk312Sf4munDVTzMjPrrk6aLMiV85Lq7LZvpsu2yXU6Ok8Y8QX1T0PCy74UVZc3KvHe1cbO"
        "zlNpbvt3ZqnXdJo6vfXF7S91zw2ui2WXy3baz8Si6br1Wxp0qE1mMcrbm+eOvTP0N+9E1CGdi02QmnCUV1Mnq2m08QadLGyFy2R6"
        "wmvtQfuikfC3iTL0HFxcHVMv65ZKHNbbGakpb9d4tdGkXHiat8MJ12KUZdpJ826NN1E7Oo6cnld+6NoLNeEasVhvf0I/g5mZwtlL"
        "C1KL8vfau9dpr3X+KJVkw0/iDTrMbLop1DEtjy21XQU4TXpzJ+vzPxPO0rV746bk2Y92RbFyWLOac5Jd2lvv09/QxuVwdmaZb5uj"
        "5biv/wAvfLbp8pf4M9oqcGp0tuq/VHnKVOqnGp6P9yquN/oq4GsWq3hvV5aVWk2tOzIuymMn6xmnzd/fcs36Jngzpng/rWbxFxZq"
        "NGVrTi6MGONCU66YNfHZzcqfNLfl29Fv79Ozj52u4Udr9Its7vmq+Lf8tz9z4u8uvbIpyMVPrvOtpblys/GGq2SSniSX+5Z+qaKt"
        "Pwvp9Sr7WnHD8nt8jazTuMdH1a1VYuo0WXPtW5csn9yZmk99zTWXGmLNxlKx2NfZls2/wZJvo7/SN1ni/wAbuIvDjU8PzNOw9Mhq"
        "Ol6hyS82UE4xsVjb2abn8Pbbkae+/TaPhnxfPW7h2temoyxlNcum2H69GyI1LRvsNP2sJZRtKADZpWQAAAAAAAAAQzxp/of45/1F"
        "n/3awmZDPGn+h/jn/UWf/drAD+YuXf8ABf2HBzLv+C/sOAD0a/Qmf04ce/7OR/vVR7HHjj+hM/pw49/2cj/eqj2OAAAAAAAAAAAA"
        "AAAAPzN7I0c44xbdB8SeIcfJqau+vWyb/ehNuUZfipJm8jKj8cPCKfGMKdb0iuD1zEilKmXRZda7Rb/eXXlb99n6bQ+p207iknDn"
        "F5Ln4W1Slp13KNxtCosZ7POVny6fU1jWp1YkNnJqbe/z5mfSvWrZ3K13y5+6TfRfgfTUdPpzLb4TjOnLok67KbYuuVcl6NPsyL52"
        "XPTppNLd+q69SlNSize1KnTrrZblhYPEE3VPzf1kn0Uu3Q7P8pQnWpN9d+qIBgalb9X55RS6N7t9Gj8/9IoypnKNu0lHm2j039uh"
        "6qbS3MWWm5k+FEi1DiGtZTqrlzPflaXuyyvAziDQdC4otyda1rA03I+rKjHry7o1uc5z3fK306cqX4lG6JTHOv2U3GNfxz3X4mRs"
        "zVZgyj9SjbVkOW87mt3F/Z2W3Tp1Mqyz7ZVMcjF1XT6dW3laJtcWzaN0OCr4aPrOq8PKe9EGtQ09p7xeNbJtxi/VQs5l8lKB1uIe"
        "KcHh7i3O1LU8tUYOmadCtR7uVt02+VL9qTjXHZfeai+FfiPqXhbxdotuoZF8uG67JVW1WtzjRVYkpyrfok1Gbiuj5N9tydeJGp38"
        "Q8c6tkTvjbpVeVzUcj+F/DGPN894pbP2327lnnc4prC3yauXhyavvZ1Ze6454l13w/i/z6k713xz17UOe3TKKtNxtt6lOKnbJe8m"
        "+i99kvxOjo/H3HddyvszpZNUnv5dtdfb7ttyvsS+WpXtqW+/SKfTYs3R8FeXBPeU+Vbz92YqqVaks8TJuvZWVlT4I0Y/FZfzJzic"
        "QYPiPo+Vw7r2L9WtzKuTevpGT9HHfrGaezX3GpHijwllcEcQW6NqCULE/Mqs22jfD9+Pyf8AB7pmzdukynXXOD+KL3i10aa7EB+k"
        "Nnapx1oXDGkV6TXkq++blmV1O3IVtcX5kYwj8UVyuLbXR7rtts/O8XtaTcvvLl5nj4euv6ffKFHHspv3k3jhaWcrPkuRr/iYL053"
        "Z2a/Jx663Y3F7y5dvYht71HirUvrts5YtNE+XGojFfBF9Vvv3k/Vm1Hjd4O8K8GeC0MvD03KozcizDplLJybZWQUpKU47N7J9Gn0"
        "NfLM6vTZ0vyXbJR+GLe23bbcw1a/ZXmfM2ZpurU9YhK4oxeE3HfHT4vuWR4fWQ0+Ma3CblkSTbk+nRf8id61wlp+qaJdm31Rm615"
        "k/LW0opdej9/UrbhPVZ5kKcxuMOnSPfl9CwMniSdem3UxcXXfW4yUo9V02MmLi4tSIHUKdZXCnS2edz7+GXg5l+JtKz9Q1OGJpWP"
        "fKmcMXrde47bd1tWnFr3fXokbOcO8MaZwppVWnaViV4eJX1Vda7v1k33bfq31NROC/FHijgDGzsLR8bGvpyMhWO3IqnPZqKj8KTS"
        "6rYsXQfHbjWizn1bRcHKx91usfeuaXr+0zJtKltQWyxJ82UzXtL1a9qS99Okn7scpfTv67mxYI5wXxxp3G2A8jClKFsHy3Y9q2nW"
        "/n8vZ+pIydjJSWUawq0p0ZunUWJLoAAdjyAAAAAAAAAAAAAAAAAAAAAABj9e1enQtKyM6/m8qmDlyw+1J9lFfNvZL7zpOcacXObw"
        "luztGLk1GPNnx1/iTD4epreTKUrbnyU49S5rbZe0Y/2t9F6tGpPjZ4Y+HnFXFn/TDWtIcMzJcoW4mk5PTKnHbed8k+XmS2T27+u7"
        "6ky8UNf1W3Gs5blbqmUmsx41nNPFr23jSkusYder9X1fcq7Eip4csVOFssh7wg0/1dq7L2+Jbrf7jSPiDxXcTqytrZcKxs+W/Tzf"
        "bZ4WcPODYul+G7atSjWusS35Yz/x+fTmZTQ7+DcPTLaqeEY4+Hh0xjRXHLlLf4koxfTour/I+2n6fwlxXl1YC0/K0PNypctN1Fnn"
        "Vtv0aezSMXqEp5eDV5VUYXXzglGqOyXLH2+XN+e58FNadXKvClvfOPJZkqXo+8IP295evZdO+t3dNzTqxjJdfdSby+6Seceexe4W"
        "6jDFKUovkveeFhY65WP4jH8eeH2scCOWRZKOfpzW6yauuy/5Ff52u88H5bSi1spyffYv3gCUs67UOFsqcMrDyaJSjyT54wtit94/"
        "L0foateJGM+Ftbtxt5Rx7nKdUVv8L32cf7PzRlQtadaUZ0lhSztzw1zXnzWH+hIWt5UXFSuHlxw88sp8n5EH4oysieo/U9Lgq48j"
        "vslBc2y77r26dfxOppufDR9Gqx6a55OqSnZPzJ/ZjKUn8cn6tLbp8jHZmer9YuqTbyrbIxjy/ZcWktl899jMUZuPdlOjJaxVGl02"
        "OEN+Vwi0unu2tm/nuXhRlSgoTXJfEnI+GtIvbeDVNYypPhwstd8c1vyMfDTb9AhRZRly5smlXJ1Wr4U3t8SXTfdPo+oya3fdOyt5"
        "F8o1Lzp2ddn2fb9ndrbf3PtVdPHktQroV9dUq3ZzQ3q3b3jF/J7Pp67M6H1myVedkQmqKeXlnVCez5ZS6R236rf09Nkdvek8st0L"
        "S3oz9rCEVLlnCz6dzB8Z5NWBgzyKp2zrqjXzbw5ZbvZSW3rs2RzMvzLMBz8mxJxTVXLtZJenR9V+JneItRqqxo/FKW6hz7pfb5m3"
        "t+CT39zJeE3BHiR4m4uqaHw7hW5mk5uRXblSS5MZShvyKdmz3a3fwpvubO0Kxt56e7q9qcEIvGW0u3f12XU0b408RXOn6qrOxhxO"
        "UE3s+eWunkvQ50HiSzCwaLcW+zH87GVU4wm4twkkpQe3dd018j96jqUPLg6rN3CL25en4IvPQ/oO5+mQmuJuPNKwbZRTWJXHmlXL"
        "1TlKW/t3R3eJPoGa29PVmhcWYWfdKHPTjXwUVYvTZxe/5Ir1TULJVpU6c3JJ8+GX6ZRM2us0nbwqVlwzaWV5+vJ/M1x4c0GrM1bN"
        "1PL5JVPl8mqS3+JJKUl7vd7Lf2bLI1q3TrIYH1fAswsJY723sdll8luud79Itvpsklsuib6mLz+AuI/Cy7F0rXtPWNqEoOjzJrmq"
        "k33lGXb1e3Zr2OvbqPkrKr5a73FKiFn2uV79XH06pbb9Su3dy7mo2nlcl6LY2JpVvSjbwqU/8t3v1l39OX4HQylmcMPKqlhSjZNK"
        "yUYrrF8qab+WzT7mI0biarAxHjyi8auO8t64uUpt9W5bd229+pIdXzq1O2mq6VttqjH4HJKO6+KvZ9+r2+exGs6GOrIRohOFkYxV"
        "tj2bjYt+bbb0fb8DmhU4lw1FzKZr/giw1Fu5ov2dR9ls/wD12+jLo8Kda07VeG81vS8rAVEZ5UtbybY+XGS6eVy7b7P5b9evsfHU"
        "fErVMymeLTnW4GnRplZONbblstt3J+/XZRXTdrcr7VeP8nN0XF0+V0pO2Hm5FcWt5pPlS/Nbv3MJqetuGIqlKM78mcLrJ9NopP4Y"
        "7fN9dv8ARMvTNAhUnK8rwTlJ+6nvhLbO/V/TbCPnDXdVr2M3pNKe1PaTW2X226fi85Lv8CNbT4sydRTjTGGK6YNvdreS33b7vp1Z"
        "YWLxTPQfHdV1ZN0tO1zAeTk0ztbhC2Ca50n2+wvb7TNduF+Ic/hXRLNZp0mzI0zz3jW5cro1xlavicYb7uWy232Wy369zEcU+JOV"
        "xnk6rnab5tF9emyxcatvex1P/KvZdn1l+Bi6z4Z1CtqMq0o8NGcVHLxhPbGVnKw3nfBNaReUrTTaUKv/AHFLOOv8a2NutS+lLwVp"
        "2XfVRZqWp0Y0lG/KwMNzoqbey3m2l1fbbv6bk10PxK4f4t02Ofp2qV5ONZut5JxafrGSa6NezPNDF8QdUp4Vq4bWoXfyTDIlkrCq"
        "e1dl0klzT2+20ktt99vTYsbwd4ozuB6tQvzKb8jTr4Qi6of+5sTbUpN9N+XdbdyZ1j/TijS091NNnKVaONm173fosPqt8dCUtdbd"
        "Stw1klF/Q2j8XuNNN4Xp0W3TsOrIt1DU6sG+2izkjTGe6UpLbZ7vZen3m5Pg74W4vAGlyyZ20Zeq5kV5uVSk4KK6qEJd3Hfr82eR"
        "ur+J9Wtca2XcQ4mTmaHRGU8XTsfK8iNnTatymuuzfWW3xeiaJ99FD6Q+u+GPizoeFi5d74c1fOrxMrTJ3SnS4WT5FJQbajOO6akt"
        "m9tnvuTXhrwVDS6ULy6WbhL4LP5pbZx+pgalqcrlypUniH44/I9fAfmL6Jb7s/RdStgAAAEd8QfELh3wr4Q1LijivVsfRNB06vzc"
        "nNyW+WC3SSSSblJtpKKTbbSSbZqTd+l6+j9VdOEcviO6MXsrIaPJKXzW80/zQBuwDSP+d+8AP6/ib/c//jH8794Af1/E3+5//GAb"
        "uEM8af6H+Of9RZ/92sNVv537wA/r+Jv9z/8AjI74jfpYfAnijw+4m0fDv4j+uahpeViU+ZpPLHnspnCO75+i3kuoB4rS7/gv7Dg5"
        "l3/BHAB6NfoTP6cOPf8AZyP96qPY48Fv0bH0nuCvoueJfFWucb2ahDB1HR1hUfyfi+fJ2efCfVbrZbRfU9Df537wA/r+Jv8Ac/8A"
        "4wDdwGkf8794Af1/E3+5/wDxj+d+8AP6/ib/AHP/AOMA3cBpH/O/eAH9fxN/uf8A8ZZngT+kD8GvpDcW18L8M67k43EF0ZSxtP1b"
        "DljTyVFOUlU3vGUkk3y777JtJ7PYDZAAAAAAAAAA/Mo83c/RTX0hPHOXhhi4mkaNGrI4o1KDnSreteJSns75r169Ix9Xv6JnSc1T"
        "i5S5GbZWdbUK8ba3WZS/jb8l1M94q8G8E6xi/XuJcrH0W9LlhqTvjRZsvTd9Jr5NP8DUfjDROFsSyy3SuLsXW6IvaM4Y11Vm/s94"
        "8j+9SMdVTlcXa3bqWt592u51jS8zKlzty+S7Je0YrZE4fBs8irnvoSmlt1fRr70Vi54LmTahjz6m8dM0+roUYwqXUn5bcK8lnLx6"
        "Y9CvcDJwMpSoo1OuV0ek4uaXL7/w9Tq52g2VSdseSyn9mUbE9vvMlxxwxizpVFmnxtsSaVkXs69/VdOrINicN00WTcoc9j6cjW2y"
        "9yMnbdEy9W1SUo+0UtjOV6/DDwJ4mNJ8+TJ+bbFdFWujin7vfb5E10TBjm4+PF7/ABbTcprdR+5en4lf6biTxse/Aho8Lb8i3zfr"
        "kpbyqjHdvy0n03Xf8/QszQlO6ypLeLdfLGC+71Mm0XCnFrcwLxxlxNc/2/nyJLm6Hpum6fDzYVyqs2q+OPNGU23t/Fnzz8umeBLm"
        "ShK6bTS7bJ7bfktjrag/Ps0rCfMq3lQ5k36qUUjFX3U6lh3qu2Lfm2QVkX035mn0/AzJy3KpGl70XJ7/AJZMlo2TTS1Gt803LZNd"
        "18yf8PahbjzW9jlFrZqx7ldaJivFhO65bOPZrr0Xr0JVomXDJui5S2SW+zfY7U8nS+pRqReN0WhpmfPJrnF8vKl9pe5D8q3Oxtbt"
        "zdOy8jFtcJUry31UZSTlt+7JuK6rrskjNYOZTjYsYNuUpbyaR+rMiF7jGMFs+77P7jIlFy5FPpxVKcvdyn3MPDQs3XKOXOsszceT"
        "UnHNm7Obb12e/wCZide8FdH1zHnvp8cW+Udlfj/DKG3bouj/ABROtPd3ncvOnDbtsv4EixsfzsaUt/j9HsdVSUtmcS1GvayUqT4f"
        "TY1C1/h/UuBNSWHZ8VVb3hYlsrI++3o/kZTB1KeSoKW2+y+Hu2T/AMesSGZwjbm17RuxpxUpdnKLai1/H+BSXCWfLE1SHLPfmg+Z"
        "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"
        "mRX25JdIR36qEeu3vu2+/SwgCYhBQioxWyNOXNzVu60q9eWZS3bAAO5jAAAAAAAAAAAAAAAAAAAAAFf+OfilZ4OeG+pcU16RZrTx"
        "JVw+rws8tLnmoqUpbNqKbW+yb6mlnE/06eOeL9GzMGvhjh+eDfBqflK2+da7pv4901332XU3+4o4awOMOHdR0TVKI5On59E8e+p/"
        "tQktnt7P1T9GkeSfj74M8Q+BPGt2mZVd08Gdjnp2qKDVeRX7prtJftR7pr2aZG3sJVIuH+LWGv1Ie+rXFs41aTaS7c0+5cPBX0rt"
        "E4guw8TjrR1CeOkqtZxJObgn28yvu0n36vt2ZaNPCtuoYs7dH4k0rUsLMjzK+OSoysi+qb39/kef1urzzbGspyty91JZFcdpxa/e"
        "S6SXza39epNuBvEPK4a0yOFlZG1SlJ1qM93GO/Xb5b/2mtda8Lu4oqtZUHKUeaXFlrlzWc/HoXTwp4nrTuPs17WSg1tJpYTW+Gtk"
        "s+XX6bqa9wXi4eUrcriLTMTCjXXzTnY5yW0FF9Evk/UwF/ijw5wXjZGNwrkR1HULIclmpzsT5Y+0Un8K/iaea/xqvEPiPO0vO1qv"
        "SdJqqnGqd8puqUow368vVylLpH07dUVlpeRlaLrGJjcPfWsnLtuiq6l1stm9lyqK7pv0JKy/04rVLP7Y6ipVZLixhvhys4cm9n3a"
        "jld2TVx4yo0btW04OrSi+HOUs4xvhJ5XbL3NwceV/G3EFkrLJzor/WZNkm25de34v0+8zmRw/bmSaa5F2jCK2S9l+RkuBeG56HpF"
        "GEoq3UL3GzJcPi3sf7K90u35v1JVPFhQ51OMXdB/E3+z7mip3c6DcaP3Vzfc2jHVoOf9t4XQh2h4mHw1mfyhDTFm5UI7UV2S+GM/"
        "3pL9pLvt7kT4h0t6plZOTOqHNOTscVvCPM++y9kWnl1Upxn0ctmkodOn3+hU2V4t8Nzz78XLxtRwM2iTVlFuPzyra6dottr57E1Z"
        "6pXrx9nTg5cPb8e5lf1i2tKirV54b2y326b7Fb6vUoZD2tc4QTjzQe/buvzMDq1VOZhZWFfCM8PNqcLKuXps13X3d/vRzHV6NPry"
        "cfLVkra571LZpzTb6x3XVPv7oxnEeuvC0VZLglKUfgqhFty37b/8C8WlOtOtCnD7zaS9XyPa28Yadf2uK634JSmsZjFLKee+ei65"
        "N19E1Xn8FuB/qVVN8aKI46tspjPl5YLZLffbfbsdab1DzKanLHU7lz8lar3iv87ZfD79exonrHF+FhcF6fNrUMjVq7ZOyf1uTjFN"
        "/DCFeyVajtu31bb9C7fo5eKOqcVQ1HQstzueNj15NV0952qpvlcJvvsm4vf/AJHr4n8CXmm2ctSVb2nAlxRSawtllPfi6c8dXjoa"
        "z0bxTZ3l39ihS4VJvhbw+e+H2fz32NlcXi/Ow9HycOu7zKW4wdkukpc26ly/up7Lb19TEZF+Zh2U2U5uR9Xt3au8x7rbvHbf7S/9"
        "dz6Y+TCnAnk1VyjGvIqUZ2LfeSjJt7/f6GQ4V0e/XMiWNOia0y2O+RkWLljTJJvnjJ9N1/Fbo1IvbXMoU1Jt4257b/h37cy94pUF"
        "OphJdfPb8fx5GU4BycmPFnm159t+nY1cr8i6zouRJ7bp77Nto188aeJ1qfFFGQt7fMyLbNvRpbLuW9x7xppnB/D+RoOhZCvnZ8Wb"
        "ny2+Lb0j7JeiNUc7iGHEms35UvOlVGuUMaqC236pJSfs/ifT12RY7Kg6nDTbzGGW98rMtsJ+S698kjpljK7qyr44U0ktt8J82u7/"
        "AAJXHjyqvCtqnTc4WwnXGyCSSTi1vu+nRs6XAHH+Ph0Z+PlWyqxcelWpN79d9tkvnvtt7ojuXdTPAqmrsid1VTj5V/SKSeyjBp+3"
        "M/QwvEM9AysCirGdVeo23QUY0x2nHr2nv379d/wJ+GnW06cqPC8S59cY6kX4toVtPqW97ZwlKpHi6Nxxj/L8V333Lw4c45evrMsj"
        "iOiilxjCVkvjm3vuvbp/idvK1fyt4L9bLZfBBbuT9F95UHDGra5p8lTkLFurr688I+WtvX/vL1NqPBXg7B0rQFxhr7ip2vbEhkRb"
        "jvJbp7JN/N/8it3WmRpXHDHCi/PZJc2+x46Vraq6eq1TinPl93GW3sl0aXLbtuVbxh9Fzi/xs0bS41eRosKMh3rJzd/sShtJJL1e"
        "0fyIrjfo9M/Gy424PiDomXlQ5oxxJR5d21s+qnv/AANjNT1nUs3NlnZufZ9YjJSoVcn5Utn2g09kl/xOhqmBRNUX48l5mTJuMIr7"
        "KfZb+6aa/L3Jax8XX2lUI21nJ8EW3h8PV9nF436Nsi7zRqWpV3cXOOKWOWcbL1WdvQ1L8Vfo9eJnhpg2XZ2lS1DT647yz9N3t2iv"
        "3or4kvwZBvDHXdD0u23P1nS69YnZRZGmmdrrrja3tGUnHq4x2+ymt3t7HoRXxtrWLn3205U8jFhPy5UZC56XFLZJp++3ddfUo/6S"
        "30ZMXiLhO3xG4E01YGT8VupaRQmo27fbnWkvtdG+3xL5m2NA8eQv6v2a9WP/ACxjyy+mPNYx1WMtUvUvD9Sziq1N58ufw9fn69DV"
        "TivUKdQ07Iioxd0N7K5L0a/s36r7mj5af4V6tn8J067mzyatMsv+rwt5I+W7dublju95NLvsum/oQ+zUr5+UlW4405pyt7trdf8A"
        "pkvnxA68GnGjZOUK2/LfM3GSe27j+K9DcOFJ7FLTjJ5kfrO1rVMDUcavNy3fbi0whi3fsxqj9lL29fxPan6N/Euq8YeBXA+s625T"
        "1PN0qm26yf2rOm0Zv5yiov8AE8T79cop1fQrr8HG1WOJJTswsnm5Lopp8lnK0+V7PdJroeun0RvpR6d4/wDD1+n2aLDhrX9Jqh5u"
        "nUS5seVO/LGdL9IppRcX9nePVpkbexbisLZHL35GwoAIc6kd8QfD3h3xU4Q1LhfivSaNb0HUa/KycLJT5ZrdNNNNOMk0mpJpppNN"
        "NGpF/wCiF+j9ddOccTiOmMnuq4axJqPyW8G/zZuyADSP+aA8AP6nib/fH/lj+aA8AP6nib/fH/lm7gANI/5oDwA/qeJv98f+WR3x"
        "G/RPeBPC/h9xNrGHRxH9c0/S8rLp8zVt489dM5x3XJ1W8V0N/iGeNP8AQ/xz/qLP/u1gB/MXLv8Agjg5l3/Bf2HABt/+jY+jDwV9"
        "KPxL4p0PjaGoTwdO0hZtH8n5XkS8x3wh1fK91tJ9D0N/mgPAD+p4m/3x/wCWam/oTP6cOPf9nI/3qo9jgDSP+aA8AP6nib/fH/lj"
        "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"
        "F1GyVmiapk6Q33ougsin7lu1Jf8A1MrDV/opcb4U5SxMjR9Up7xjG6yicn6bqUWv4m4gMeVtTl0wWi18UaparHtOJf8Aks/Xn9TR"
        "bL+izxzqHmRlw9HDfTadGoUTUn137voV1o3BGb4O+POgabxxoj1TA8j69LCwL67ZS6y5XOXRNRcN3D9rp126P0uK9408CeDePNVz"
        "NV1nSnk6lk4v1SWVG+cZQjs1FxSeykt209uj6mNOzWE4c/Mn7bxnXqcVK9X9uUWvcTUsvzctiU3uHEfD0LsSUofWKo3487IOMovp"
        "KDafZ9jC8Z5SzeCoajDvRZTlNezjNcy/Dr+R9OAtZzHRfoWsWO3XNK5abrpR5frVW36vJS9ppddu0lJex89Taq0nifTnPby65ZFa"
        "fpCab/JSUj2qYcW+6a+K/jKNCHs6qi+jT+Dx+KwdnDhzeIeqXcqUXpuLFT9/1lz2/iVFLgnV+KPFbUdSlVXqeoaJqGNW8u2xRxfK"
        "lHnlUq3vu4ws9ntKSae+7LZ0zIqxtX1jOuclCrDxlOXp0i5bL59V+Z9eFMaPDfD8rsxeXl52RZmXQim5Sttk5cqXdtLljt8jpKKq"
        "YT5JtmdRu52nHKmk24xj9Fn6bNeaySSumvHq5YRjXCK7RWyR0JZNuot14b8un9rKa3X3QXq/n2+8VYl+o72ZqUKJdYYi9P8ATfq/"
        "l2XzMnGKikl0S9DL3l5Ig/u+bOvhYNOFV5dUdt3vKTe8pP3b9WdkA7pJbI6tt7sAA5OAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADEa"
        "9whofFUIQ1nR8DVoQTUY52LC5R377cyexGX4G+HGLZ9ZXA3Dlcoby53plO0fVv7OxPSDeOOuWcN+EHGWpU9L8fScmVbT22k62k/z"
        "Z5VHGEXNrluelG3VxVhSS3k0vm8Hm14qce4/H/iPqWvLG/8AY9WQ6MfFp2qppw65ctNcUltHm2k29u8n0IPmZlF2NlSrfk2u3njR"
        "GPw8r7Pd9tuiXqzoWZjli3U49z+pVKu2yFs1Hnklypcu/wAWzckl7bs6Oo6k28PO+r0+X9iKk+Z3OG3NKa336t7b9PZdjSFRzr1H"
        "Ulzb/c+1LWhSsqMKFJYjFJL0R+NczKpqdLzLMmMK15NnK01J9Wlv1Ud9+q7+xGp8bWaFxXh35+n4upY9VcpPAy4ydErEnDmnFNbt"
        "PZ9/TbtuZXOyLabs6m9V4k7HzWqUV8DXxKKfVx6tLZbem/Y73iD4N3cBcM8AcScQSslncR42Vl16RdXy+TRGcFVbOTe78znb5dls"
        "knv12V/8F03/AFGOFlYf4c0aj/1PlQejJzfvqUXH16/DGfoV3bxtl0a/K3GgqIc/M5V/Zsbf2WvVLfp7Ey1TP+q8MR1fUNUrhDIy"
        "HjLEotjK/mUVLfy+6r6pc3q+2/cxnGvE3DmTqmPg4OmwxKY0xTjZY7puait5OXKuVyfVJLaKS+bIdLV7Kq8jBajkRhJuPmbPbdbb"
        "/kbdutHsb+orivTUprbf88HyxCvOi+GL2LB4d1Cq/BthvKcoyUVOxbOC3Uuy+/Yz0rFjXxohmeXj5Ea/PuaaS32lLmX7Sg/7CvOA"
        "c3L0/KzJvl82e04Rmt3ts4y6P02l/Ak2arcfFycVUKy6qyELLlLfy+rSSe+3V+vyND67Y07bU6lG3+62sfHH4PkfZvgjU43fhyhV"
        "qv7icX/6vCb9Ekz9ZGo2Shl4NORCvG63WynJRU+Tfl2/zviey+ZiKF9ftoort6SblYtt3XCP/FvZGUzuC8h6bg6rl82DhalCdmEk"
        "k42wh8M5Rb9OZbb9N3vsfHgjEuWdnVRnXZKb5YWLpy1xi5SbT7PpLp8l7mVc6Headbfaq8MR+HPlvg4s/FmmaveqxtKvFJ+TWUll"
        "vLWH8PhtuWBw9TiYeRi1wpx40qt2yjltNSkotveK79ey7trr7Eb4i0vT9Z0+VGo1/W5Sn8HmR609N+eMvR+m3Z7dTPQ1NVw0vJuj"
        "TdTU+RY6fK3XBp7S225U+yfd/EYPU8zK863Esx4U5N90Zt2/DKD6yS3b+FfFu/uRUac6kainGTTXXP5lwurK3vLadtcxThJYa+P8"
        "ZcnDmuRnTRbCzePRRlHp137fLbZdPkTzA1qudld8/Lt2nHmhYvhnts2mvUojgKGrT4TydYnRdZpT1GWKszl5oyvcFZKD+bT5kTTG"
        "1qqEI7TnsujcXutv+PoQd1Zzpz2PlDU6MdMv6tpGWVF7Py5r47lka7xNVmZFuTVCqm/bblpjy11x9F06f4lY8T6xupJvnmuaU3vs"
        "+ZnGp8Q+VjOfNzPbq99o7d9vvK913iWNlMrIzlJc27ls90vXZerPaxsK1zUxGLZA3N2kt2RTxZnnahh6VbgYt2XfXdOKVT2fLyrr"
        "v6LdIwHCXE+peHmpVZrwcZZXlSrhHNx1fVXKUWnJJ/DzpN7N77PrsZ/RfEX6jHVVLCw8jIzKvq1VmVSrnjwb/wDdp9Iy26c+3Tfp"
        "sQvP1rM1LLycLIxW8GMWlOuPM5PZNdV07/kfUWg6HS0ajGNT3ptYb9d2vTp5kHdavdXNvC14/wC3B5S8/wA/yMpwdxPnYfGuNmLJ"
        "c19aTUVLdQp3fPzPZbx2l6+33G0XAnjZpuk61jWYepqrKUlFKacI2f5qbWzZQ/ib4F699HPXsTROJb8TJztR0+rUYW4cpuuNUpOP"
        "I3NRfNFp79O+2xHePePNW4q16m3Iqotrnj11Q+r0RqjVCK2glGEVGPbf1b9SM8QeELHxG4XNWcoySxGUcd8rO2+H5omdF8T3eh05"
        "20YRlCTzJSz23xvtn0Z6OZOfp3ivj1ZenZdeLq9dfl2Yd8uSE/8ARfozGZHCevYmm6tkZ+HkJ/q+abjzc/x7trbulsjVjgHjrIjo"
        "Om2Zt1n1tUx3sjJp7dk319kWZpH0k8zRYrHjxHCEY9FCU3PY+XrvTakbqrSrU5TlFyTcN8tZWWvrs16dTfMK0KVtSrU6sYQkk0pt"
        "JrOHhP8AZlj6Fpur6jnxng4mTlWp7butuMl22k30226Pcl/EOVw/4QYebq88hW58aJShHdNYqa+Lr6v0RUOqfSFy56U8nUeI4Y2E"
        "k95+YoqXyik92/kk2a7+InjdZ4gXvTsWN1GltqKsuf6y+fo5L9ley/F/LnTdKuK8n9noy2eXOSxw9+Ff7vi8bPCMS91G0pVqVK8u"
        "IR42koxec5fV9F8F2yNT17J4p13O1vMxt8nVshyrsUt3BR6KLXyTivTsZbKwmqZL6tXj24UY1ZcINxm3zNc3K3vKXvt0+4h+k5GH"
        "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"
        "isjgnO1fCsjGyGbpCWXXZFrdShKtuSW23dI3P0f9HXpmnKUMjjnUMilx5fLhg1xW3pvvKW5tNwTw5PhHhHR9EszrNTlp2LXi/W7o"
        "KM7VCKinJLpvskcW9CpFONTkeFLTOPept8jy38Mfog+JPiHPUoV6VkcPPHx1Ou3XcWzHqyfiSdabjvGa79Fttv1R9tY+iB4ycNZN"
        "dz4JeoRq23eDkVZMLdvVx509n6rb8j1d5UcOCfdGBV0K1q5e6b7G3tM8a6tp1GNCUlUS295POPVNZ9XlnlDwN9E7xT4z1SGm38Ka"
        "loGPZd+uytSgqMamL6SklJ80pJPoop7+56paJpsdH0nCwISc4YtEKIyl3ajFRTf5Hc5Envt1OTNsNNpafxezbbfcj9d8R3evun9o"
        "ioxhnCXnjPP0OQASxVAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAARPjfxJ0ngepRy5u7Nsi3ViVdZyXu/3Y/N/huSbMyI4"
        "mNbfN7Qrg5y29kt2aw6BbLijWtS1zUa/NzMm9Tg5deWP7CS+S2S+4wrqtKklGHNlg0mwp3bnVrv3IYzjm2+S8vMlmv8AFHEvF+E6"
        "qJ52Hdk9KMDTZqFr6dpT9OnVttJdzWrizA4l4R4rtnh6vflWYXNVbbLLtvgr+snTGU3u2lB7y22ez9DbnjHVsXwx4Su8qcXreTW1"
        "5kF8cF6tfJenu+voU9qfBbhoWh5ThKF1UI58vO7yvypKNcZfONNf5zkRVxSbXvvMi46TeQptKEFGnJ4W3Pu/Tp8dyrPB/wAP6fFz"
        "UszUsurEXFVEIZNWl2ybxsip9bHF7pqxS77vqpLtsy9eC7+DtPz78LWuCrNJycabU5wtstr5l33g3uvu6lRcA0ZnCeRo2Zg2eR9Q"
        "vthGyEJKacbbFKNjf2k5RnH/AEdvvNrqcDR/FnQsfVaObDy/sSshtz1yXeE1+0vb5NbNHFtTTWIJcS7rme2rXk6eJVHL2UtsxbTi"
        "1s1ts08Z3Ta38jpPjDwx0vE89W6XjxW8VyYzVm+2+23LzblbcNcXY/GXiLj4+lV3LDjmQ+rwyJfrFUvilJ+q+zJpP02Mrxd4Ka9n"
        "ylXj0Y2ZzdHcr1BL57S6p/mTHwb8GKfDqu/Ozrq83WchOHm1pqFNf7kd+++27f4djI4a9aooygoxXMhVV02ytalaFVzqSWEm8/H/"
        "AJ+BaMXutzk4S2OSbKEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAfi2tWwlCS3jJbNP1RQvFnhlrnDdk3okLrMbmi6L8SW1tLUt0pJdemy+JdPfYv"
        "045d3ueFWjGqsMkbO+qWUm4bp80+TNc+C/D3V+KtbWq8QQyHhV7yyLc7fntS68uz99vToluSjxFqgqNLhKEpX6llyzrE/wBiEK+S"
        "uO3okpL+JZnEsHk42PgxbX1y6Nc2pbNQXxSa/BbfiVB4gcQLVPEaOFjxU3jqGLHk6tyclvFf96X8CNqUo0IOKeX+v7fiWSyua2o3"
        "cajWIxTeFySW34/gRjS9Crz/ACYWVLy5Zrw7Jv8AY+tVwnTN/wCb51co/wD7jM5wTqkuAeI9p3Tjg2SVGTRL9h77Jv5xfr7bnd8M"
        "dDetcM8UYFVrnk104+Mr33WTS7Gn8mpcpz4gcN26vg4HElFaUMyqKzYRb2hdsk3t7Npr7/vPBxlGKqw5r/gyKNzCpVqWVd+5L8Xv"
        "9d8eaLzi94p9Hv6o/RheDs7+UOGNMu33k6Ixl98fhf8AYZonoviSZRZwdOTg+a2AAOx0AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAI7xW1iZei"
        "6jZ/kMbL5bXvsoRsi4KT+SbX5lDeHVcuIvFSmeRJTsWXbkya9eXeS7fPY2UzcerLxrKLq4202RcJwkt1JPumascF2f8AVp4/5Gl5"
        "c5LT677YVWWb711WRbrcm+6+KK3Iy5jipCT5ZRctDk5291CH31TePTf9S4vB+rHx9W48hjLeuWv3Wcy/abS5vykpL8CV6JgUxx9W"
        "021Rtpjk2fqvRQs2nt//ACZEfD62vSuFtE1utp42XXJZkl13lK2clY/mpSe5ONOrjdqerWLaVdkq109doLd7/ij2o4xFfzD3IG7y"
        "qs/5usIhnh1xLRpms6jwjlN1ZmJkWPH8x/5avffdfPZp7fNssnde5rV9IfhLJ0vi6riLHdkMfMrjW7q+jpugml1Xbmjts/8ANZ2+"
        "CfEjiujTa/NzYZ0YJRcMqtSnHovXo3+ZjwuvYzdGouXL0LDX0X7Zbwv7Wa95LiT/AN3Xf174NiwQrQ/ESrLVa1CuOLz7JXRl8G77"
        "bp9V95M4yUtiRhOM1mJUa1CpQlw1Fg/QAPQ8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADhrcpvxn8OLNQ1vE4lwq5WOEFTmVwW75Vvy2fct2n8tn"
        "6MuU4a3POpTVSPCzOsrypY1lWpc+XqnzRSPBnED4Zw6tOshDI0e3dSpe20OZ7tx+W73a/LqWLw5iWcKXR026xW42TJzotXpPb4oP"
        "8uhXnitpFVWRr+VResDFwMCi+cYRXK7Z2Ti3t6Nrl7d/4k/02cuJfDvT8mp7ZFmDVfVL1Vigmnv96/iYFPKk11jy/QmL5061ONzF"
        "YU3iXrhNP67kh1TScPWsC7EzseGTjWraddi3T/4P5leW+C9en5ErdJzXCtvmWPkLpv8A6SW/5on/AA9qf8taHg53KovIpjY4r0bX"
        "VfmZEzJU6dZKTRD0bu4s8wpywuq6fIoDxB07UNDwXTlY1tMLk64ZFS5629unVdn95mvAPxHs1yq3h/PuldlYsPMx75vd2V77OL+c"
        "en4P5Fs6rpmPrGn5GFlVqzGvg67I+6f9j+ZQPhRwZdw/4qfV4TlbHB89WzffZJxW/vvzIj5U5W9eMoPKexaaNzQ1HTa1KvHE4LiT"
        "/nya8zYoAEuUgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHT1Sd0NPy3jpu9VTdaj35uV7fxOHssnKWXgpbxistzuF8/Ip5Xj6hqcabJ+jqpi+Vf"
        "jNSf4FjeG6nV4b6PXW/Mtqw1Wl/nRTW35o7uPwrg5vCGLo+ZjqzHVFcWpLZqSSfN8nvuz6cMcP38OV3Yv1iF+E3zVfByzi/Xf0fp"
        "2MGnSlGpxvk1+5N1rynVslbJYcZN+qxj54OxwppM9D4c07Btlz3UURjZJdnLvL+LZljhdjkzYpRSSIWUnJuT5sGA0XhuOm67rGqT"
        "alfn2xa2X2K4xSS+9vdv8PYz5xtsHFNpvocxnKKcYvZ7P55/I5AB2OgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB/9k="
    ),
    "6_2.jpg": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAMCAgMCAgMDAwMEAwMEBQgFBQQEBQoHBwYIDAoMDAsKCwsNDhIQDQ4RDgsLEBYQERMU"
        "FRUVDA8XGBYUGBIUFRT/2wBDAQMEBAUEBQkFBQkUDQsNFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQU"
        "FBQUFBQUFBT/wAARCALQAtADASIAAhEBAxEB/8QAHgABAAEEAwEBAAAAAAAAAAAAAAcBBQYIAgMECQr/xABQEAACAQMCBAMEBQcH"
        "CgQGAwAAAQIDBBEFBgcSITETQVEIImFxFBUygZEJI0KhsbLBGTNSU2KV0RY1OHJ0dYLh4uMXJJLwNENWc5TUZKLx/8QAHAEBAAIC"
        "AwEAAAAAAAAAAAAAAAUGBAcBAgMI/8QAOBEBAAIBAgQDBQgBBAEFAAAAAAECAwQRBRIhMUFRYQYTInGRFDKBobHB0fDhFSNC8WIH"
        "M1Jygv/aAAwDAQACEQMRAD8A+qYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAo3hDKAqAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQCoAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABTOAKg6Kl7b0ZqFSvThN/oymkzuysZz0ON4c7SqUKlHjHU5cMQ3tvaWhzhY2MFV1"
        "Cos9Vnw15dPNsju43juG3vHGpqFeFVYk49MYfwxg76us0brd2pXleaSUpqnn0XRL8DGLy7nc3VW4k2nN5xny9DXmt1+XLkm1bzEb"
        "zERE+ENgaHQY8dIrakTO0TMzG/WfD8EpbI4h1tSu4WGpqPjVOlKvFY5n6NEgmttteztrmlWpZjUpSTT9Mdf4Gx9vVVahTqLtOKkv"
        "vWSw8G1l9TjtTJO818Vf4xo6aXJW2ONot4OwA4ynGEW5NJLq232LEr7kDqpXNKum6dSFRLvySTx+B2judgAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAUbwYtQ4o7Uud0XO3KWvWVXWraShWtIVE3Tm1nkk+ynhp8uc9ex1m0V7y9KY75N+Sszt1nbyZUUI"
        "/wBX4+8PdB3W9t6hu7TLTWovlna1Kv8ANy/ozljli+3STTIa4y+13/k/vSO39s1KVW0tqPi3mpxoSrKT6+5Sf2VhLrJ/d6nhk1OL"
        "FG9rJHS8L1eryRjx45jeN95iYjbz3bSo4Va8KMJTqSjThHq5SeEvvNX+Evtj6Rr2s19L1zU7edJ2srq3usKM3yrPJJLpl9cfFY8y"
        "76tv6835dK4jXjDS4+/ClTmnTjFeba6Sfq/L4FZ4x7SafhWCuSKza1u0fzPh+v5pCnAdX762LLHLEd5/hM15xD0q3m6dCVS9mv6i"
        "OY/+p4R4JcSYpOX1dNJf0qyX8DX3TeIe49x6vKGz9vW2qbat6/0a41u4vY0ueov5zwYP7ag8JvzfbzJPuLylptGDryVSo0liK+08"
        "dcFGy+03Epr72160jyiI6fXeWV/pmnpPJyzafn/DP7PiLp1blVxTrWcpdnOPNH8Y5Mjtb2he0lVt6sK1N/pQkmiLdJ1WyvY8tai4"
        "dM9Umi0XO9bXaWr+Lp9Vzpf/ADIP7E/h/wA/IlNL7W2w1pk1dq2pM7bx0tHrt4/hsxL8L97aaYYmLR9Pqm9vCyYNxP4u6RwtsrSp"
        "fUq17dXdaFGjZWjh4sk31n70klFYfn18iJd7e0/fXkqtntfT50alOr4LncRUq1WfZRhHqll+bz9xDHF3S7rd2s2Frea/W1PWbq8o"
        "2FKtbuHg07vm5q8qOU+aFCK5XNvrLmSwkSmr9rdNETGj+KImIm3hG/lHefHw228XGn4ReL1+1/DE+Hj/AIbkbA4t7c4k/SaekXUv"
        "pdth1rSulCrCL7Sxl5jnKym+vfBmZov7D2yLrXd9326tR1O4vrbS43Nvp2JShGo/FlRdWazhtxjL3c4XR90mt6C18M1dtbpozW79"
        "Y6eiO4hgw6fUTTBO9encABKo0AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADEuIe5a2g6bSpWjau7qXJCS7xXm18eqRlpGHFe"
        "u7bWtHqv7EISlj1xJEZxLLbDpbWrO09PzlJcOxVzamtbRvHWfpG7AtQpXFG9krmXi1MKTk5czefizKuHm862m6hS0+7rSqWNaXJB"
        "zefCk+3X0ZimqXv0m+q1oJqnLolJdUsHk5uno1jt8jX2LVW02b3mOe0/VfsmmpqcHu8kd4+jZddjhXlyUZy9It/qLNsvWHrW3LOv"
        "KSlWjDw6r/tR6P8AHo/vLveLNrWX9iX7DZ1MkZMcZK9pjdrO9Jx5Jx27xOzXSFV01c03HmlWf233j1ycPBUopY6JZE1zNrr0f6zt"
        "SaWV5dF8TUsz16trV6R0eWK5mvXrnobFaDJy0PT2+7t6b/8A6o14dNxykuq6/M2H0BY0LTl//Hp/uotfs9Px5I9I/dV+P9aY59Z/"
        "Z7ak1ThKUnyxSy2/JENbj1293hdXUoV3b6VQbVOPVKWPNrzb+PYkbfup/VW1r2opcs5xVKOPWTx+zJC1a7rUdMp2rgqUav51yTy2"
        "n5MyeNaqazGCJ6bbz6+UMbg2m54nNt132j9Zl1adqVxpNeNzaXE6M4Po4S7/ADXn8ieNra5HcOi294sKcly1Irymuj/x+817futz"
        "XVR7L4kucHajloV3DOVG4ePvijB4JnvGf3O/SYn8mfxvT0nBGaI6xLPwAXpRwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAALd"
        "r2r0dA0a/wBTuP8A4ezoTr1Md+WMW3+w985ckW32SyyD938aL2+hqFjY7ftb6w8OcLmOoV5UacqLi005JPrJdEkn3MbPnphiOaes"
        "9mfo9Hl1d9scbxHfrEfqwe89rm40+xpaneqhZ0eaSq2ioufJju85y0k8t9DRrhlrO5tf3LqGdbhZaRO+rV7m6qxS+l3E5upz9XzO"
        "bXXOenT5Gd7Z3Rs3SNfvrzXZ3Gq6FK9lGhbXUIzlSpJte+s/nJZXL1XXHVJkd8ROJ+m/XV/Ut7220zS7tuFK5tqajCMfEb5Uopde"
        "VR69+nUp2rvmy0jnnefCG/OFcP0umvb7Pj5a2iN7THT9+2/VmnEbgRU2Xthatom/Jbhq3NZXt5aypxnNpy99+LFtcy65U17zX45n"
        "sfjjp+3tt3torajqNzVtvCnBrpCDjhSj6SUuuc9SINO4oLRtrahbSq1tUtK1F05x02lhOLhJxnN+rcl1fn80Y/we2pqvEirqEdIt"
        "7TTdEtZOnOtUoqrKrUjDLp0lJtJJdX1x82YkVvba9ej3zTjpWdPqN77dp6R0/B7luC2u9xThpdW1nd1a0p1KdzJpOnThzzlFpe5H"
        "Ll7n6ffySJi4cbxtuI99p9neVvqrbjvY0XZWU5UaF240KtR0pSTynmMW457Sw3nCIh3dolTY227KveXEb211G+p2Fes6FGlXtLdx"
        "lTh4UqaWE5OM8vtywTT6kx7Qq7G25sS1qVlOOtWEna2EINvEpR/nJ9UpdpNyabz8zyz6S2txWxzO0efr/MeCAz3vqI+Gu/Xw+adt"
        "garR27os9BtIUqNPSrivQhRi+1N1HUg8enLUiXm41ylOEa9SpHnfXCecGoWm7zttuazq1a2v1j6RC3naRq+5XU1KbqVce9nKah1x"
        "htdkkpZ1biJp2qbTpXtnb/Qb+1tVKpXVRSp3Czh9ElhrPxNc6/2U1uSuS1c0TMdYjr18/lPk610fJta1ekztvCQ9V33XsoylGfLC"
        "p7ij2bfZGAa3vy7V0vGmo1HleG3np6/gebZdH/KmnK6valVU4yUY0oy6zffOfIlHROG1prMJwpaPQqycHKcq1Pnly/Nmv9Npr2zR"
        "htM2ll3tg0sc0xEML2jY0dbtbvUtQqxpWMZc063NjxJqMeZ5Xo1jC7vJ7dkbSuty7xo6/TUaVjaWte30u0ceWOZR5Y1El9lLLXTu"
        "2/Q8W/r/AGrsK2t9I1qhXpUbi4hSt6NnSlKEZylytrl6R5cuTz5J930M/wCHm6NLtLqlp9Wty8zp07WrLo3hPCknjHMn0eMMm7Ys"
        "umtW0drb/wAf4ROp5c+O/u+sx5eEPR7KlKlw7tNR0qlOV1bW97XoeLKLUqlPnbTS6deZSZtXa3dK9oQq0ZqpTmsqSNXdH1qz0fiB"
        "qUekKV3ONXr2XN5/+pSX/ETbpF/W0nFagncWlT3p013XxXxNneyfH7V95iyzvTmmeneu89/WFE4ro4i1bx0mYj8WdgtthuGw1JYo"
        "3EFUXenN8sl80z3qrB496PXt1NwY8+LNXmx2iY9JVaa2rO0w5gopZZU93UAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAj3jFZeL"
        "pNndKOXRquDfopL/ABRIRZ926WtX29fW2MydNyh/rLqv2GDrsPv9NfHHeY/PvDM0eX3Gopk8p/wgOrWldVuepjmaS9O3QShBpvv6"
        "JeZwfLTacnypLLb8kdUdRjNJU6U6mf0sYX6zVMz5tpRWdvhSdwh1HkqX1g+zxWhn17S/gSXVXNTkvVNEF7L1J6Zuewqt8tOU/Dn8"
        "FLp1+/H4E7PsbE4Jm97pOSe9ejX3GcXutVN/C0btcaylTrVFh9JNdviFJ4jFPKXkiup2zqXlxTqqXKqssrOMdWeRaZbt86hKMk+j"
        "UnlmvrRtaYX3HETWJmXpq8sqcmotP1ZsHoq5dHsV6UKf7qNfKmUmm+sVhmw2lLGmWn/2Yfuotns9Hx5J9I/dVePT8OOPWf2YNxfu"
        "+TTrG2z/ADlVzcfVRX+LIu5nUxzZfIsLPYzfive+PuGhQTyqFBNr4yef2YMJptSeE4y9MPOCK4rk95rL+nT6JbhOP3ekp69fq65L"
        "MMYz16EwcJbfwtszqNPNW4nLL+GERHyqLw0ko9fmTvsqydhtjTqTjyydJTl85df4mZwHHzam1/KGHxzJtp6085XwpnqUqTjSg5ya"
        "jFLLb7JEf6nxLuK9zOno1krilTeJV6vaXyXToXPUarFpYick9/qp2DTZdTMxjjskHOSphOz+I1PX7lWd1SjbXUv5txeYz+HXszNV"
        "1R3wZ8eppz4p3h1zYMmnvyZY2lUAGQ8AAAAAAAAAAAAAAAAAAAAAAAAAAAUykddxdUbWk6larCjTXedSSil97Ig3PxN1V723jtu3"
        "q07R6bZ29aznD7c3OHNJyfom0kas7m3nq1TWZUNWuLq7lSeJ+LVlU52+zeW+/foVzV8axaa00iszMTt5LlwP2aycaibVyRWI9N5/"
        "ZuvuDi/tDbMc3uvWqk88sKMvFlL5KOSPbr2u9p291OlCw1StBYUKnJTjzv4JzyaO6/e315darexrOSjT5LayTxzuPNLKf6Lb5U/k"
        "yz6xq0LGxpXtatUV5c1X4XgyTSxTafX/AFn5EDk49q8n/tRER9WztH7AcPrG2e1rWn8I/KP3by7g9rqzsov6v0aVzJpY8St06vzw"
        "sGr+8+JFeVxSqVLq5pUbm7jaVKNpHnxKpLljl5Xm0nhPujDNk7e3PuzcOmXlvcOy2zTpOlOrdJ5q1Pd+wu88YfVL7yW9D2toWwp3"
        "dZSq3134lSq7u+5fclJ5aise7FNdEuvfqYObW6nPauTNfpHgzsXCOG8Jm+LSY5m89O+/77fuiyXAF7l1uhqGpO40vTKdOVatdyqR"
        "jUrScm/sdeVr1wljHRvLOG6uG+0dL267fTtGt7rT7SrG9de7fiV7qtTaa5ptZjDP6KxF+aLrxO4ovVrSrb2ElG2bSq1Iya5nh+6o"
        "+SXfr1ZauEu69C3prEtG1tV5afb01Cc/EjCDnKWOWa7uPbMm+iz0Z56fUZNTl5ebt4pjNpsml0nv88dP/j6Iz3dxD8TbVejcaPHS"
        "6cq0q93fQjl1pp9YuS6JKWcJdOvXqWLhnrGo6RtHUfpWn3dhpNG5q3TVCnLNxzv3I05RTTcuZ+83hRzLr0TyPe1Haew91arLRYUa"
        "FxetUpwtkuSFBTXNHklzQcZPpNJZkknleeey9oHW46Npm17SwtaltQgnawo0ow8GTWJS6LL6derxnBJ2ryxNbyhqTrM81nHSIrG+"
        "+8+fj1/RDW89wXvETauiaRpsrfTre5q1XWqKnKUIwo1cRjCXVtxU4Pr1ky6cRdkbx4abQpX+p2tnqtCVONzRqus4TlTSz4korPZY"
        "fLnOMnu0Z1Y7/wBTsqUaH1dKrZTo2PNGFGgoxk51YwT6z5qtR4Xfz7rEi769m7V6+yHdUd4/WeoRopx0qpCP0etRceZxjiT5ZuLa"
        "w+memUSWkrET7mY6fyr0am2HmyVnad5jz39I7/VEnCfhduHipCGtR1Jbf0erUbqanqEHKNZN5cY0U1zRTSxJtJYWG+psDP2c9Bs7"
        "S3tZ791DUnJc8/BtYRo/2c+90WevR9TWSy4jVNStNPVetUpQoRVK3s6LcY+iXKuiUY9W/kkS3p3GetO3trfS3Sd9bwTrXlWOI04d"
        "EoQh+ivu6vzJPU8P2jasbzPdg04rqNX2vyxMdo2/zKcobfudpaQrfTtTp3V/cXEKcak6KULSMm/flHPvdm0s+iZn9HcM7WnTnTu3"
        "KjSSUpZ5XUwvtPr2z1wa6LiNHQbavptzVUr2vSThNT5ouTaefn0fX4HGjxVtatpJTrxT7QzJPy69jSHHOEZOG5a2wY/htvtt59Px"
        "8mJkpk1Oo91a+7YLcHEehq9Klb/RrR1KElL3qfWTS812+PqR1uPW4UbGWoQlTmpNuHl4bT6wz3/5oxuNpu3edhC50fRridrTSnOt"
        "Oi4xfTP2umfdTeV2x8UR7qm77ndNzpOnaXmcrutTjTpd8t9I9PRZb+4rsaHVai1bZvH9kjS+HR22rPbu2r2tGfETa9hqVnJR1GnR"
        "c5VZRyl7zjKNRd+WXLnPk+vzzbQOIVzt/FlrFtWseWPRXEv1Qn2nH4oxzTHQ4ObD0q08ePjWkIxnVl0dWWMzm16N5K7a4n6Xul3F"
        "tfW8Lim1zztpU1KmoP8ASiseWevoTmTgmTSYoz6W/wAXjHp+/wAu7GjT59Xhtntj3x/mk+34laTdxUqlNJY6VHHOfjlHdX3no7TX"
        "PTnj+hUaMaocMtta5Qp3FjcXFjFrmUbaviMfueVgtepcD7mE/wDym4azg+6qUIv9aaMC2p4tGPeOW8ee0SiIw6Hn5bTNZXTWONdr"
        "smavKOuUaVjSTdW1ua3i5S8oxXvfh1JT4OcY9vcbtpy13btedW3pXE7SvCrBwlSqxSbjh+TUotPzTRq9r/BDV6uq2tGrqtmtN50q"
        "9RWs/GjHPWUVlqWFnp0z6m1HCPY+1+HWyrTRNp0adLS6TlUbg8yqVJdZTn/ab8vLol0SNi+xGr1Wa+bHqcnbbau8dPlHePw6fih+"
        "NYdPjpS2GOvnt+ss1ABtpUwAAAAAAAAAAUbwvU+S/Hj8snu7ReJGs6Tw52xoMtuaddVLWlfa1CtXrXnJJxdVKFSChFtNqPV4w289"
        "F9aT8s+4f8/aj/tNX99gb2fy0XGz/wCndk//AIN1/wDsG4n5P/8AKLXntVbl1PZu79EsdF3VbWcr+1uNLlNW13SjKMakeSbk4Tjz"
        "xf2mpLm7cvX4fm7H5IX/AEv7T/ceofuwA+6AAAAAAAAAAAAAAAABRrKKgCA93aStJ1+8tse6qjlDP9F9V+0tMYNpqKy/gSDxb07k"
        "vLK9iv5yLpya9U8r9T/UR/RTT93CWe5qvX4fcam+Pw3/AF6tmaHPOfTUvPfb9OhnwlmOcpZUl6k/6DqK1XRbK7Ty6tOMn8/P9eSA"
        "21KOFhd+i9SUOEuqO60e4spvM7epzR/1Zdf2p/iS3As3u9ROKf8AlH5wiuOYefBGWP8AjP5Sj3X6UqOtX0MfZr1Onl9pnii0mk8J"
        "4yy77vpeHufUl3/PSfX8SzxlnmXSLaILURy5rx6z+qb0882Gk+kfo4TWU31y+2TYfTGvq21/+1D91GvNSfLTXXLw/uJ3uL36u2u7"
        "rKTpWqks+vJ0/WWTgFop720+ER+6u8cibe6rHjM/sh3dV7HVdwX9fOYSquKb69F0S/UY9PSKLqylSlKg+65JYPZHMnKT757+pyjz"
        "LPLHq1+BVst/e5JvbxndaMMe5pFKz2jZXTrGV3eW1tzOUpzjTy+7y0jYqjTVGlGEekYpRX3EK8P7L6buqzTWY0W6jx2XKun68E0X"
        "FeFrb1K1WXLTpxcpSfkl1LrwDHFcN8s+M/p/2p3Hck3zUx+Ufr/0wfihuV6fZw06jL85XXNVafaHp97/AGEcVtQrWFs7OnKEcvM5"
        "wffK7fwOWvarPXtVuryq5JVJPki/KPZIt3g5S9c+T/UV3Xay2qz2vHbtHy/ysGh0ldPgrS0de8/P/Du0yUrfUratTbU6dSEk/jlG"
        "xi7ECbQ02WpbmsKKXu+IpzXpGPVk9rsWL2frb3V7T2mYQHH7ROWlY7xCoALWq4AAAAAAAAAAAAAAAAAAAAAAAAAANTOPkY8OvaK0"
        "bdt1cQt9F1vTY6VczqyxBVVP3M/F+6l8sET8c9qU9Gr0rzTq1X6dzSlLlX85CXq/xx8zb72geEFrxk2Dc6VOKWoUH9IsajeMVY9U"
        "m/JNpdfJpM1n2dtTeOrbDjS4g6ZDQaNtU5bRVavNXqQTw1KHVpZ+y2+z7dMug8X0eSM83iN62/Kf7+y/eyHFp4drIpb7stZY3d9c"
        "6jR0yytat1fXKcVQpv3ovrlz/oper6GdbK4GW+iQepbjrUtTq0ZKVKzak6FOXfr28SWf+Hp5knalR0XaFKFnpVhTjWm061aazUkv"
        "Lnn3ln4vyLVc7hozVedKrUqOl70ote5nHk/gV3m5I5Kt85OIZ9XXfHXlrP1n+HTW4h6jR3dU0p6YqVvG0jcPUqmPDp5bXhqK6J4W"
        "UunRpkd65vi51h3cpzVvb0bmpCEIVFU56ecQn5YbXXHlktGt3moUKvOtdqVLRX9e5rUp00vpEZU+WnQf9mDy8vuyKlvmjq04VI2d"
        "zptana/SKtvlqKjKTiovPVvMMr0R0vW2aPg6xH9/M0mLHpskTkrtae0T4x038+2/SO/SXdrW56V/cXVCzuIVrdVZRqTovmfiRS5k"
        "15NZ7Fv4U6Nfbw3bX0e2vY6RbuLr3WoSj71OnnHLBJpynJvCj06+aRL/AAk21s240+93BvaVGrLwFK1s6bxGrUl9lSXTrjq2+j/b"
        "D+694WG1t+3Nxt+yt6FrXrJqlY55JSi/dXwecpY9Sb0uCunrHnLA1WtzavJatOkU7zt0n5b90ycXPZM2roexaOt226NUlqlVOrU+"
        "mSp80VJdpRSxJ9F2fRPuyH9g6bQlvOpSvLq703S7KhzSpXLTlFcq5IqpJZa6t588p9Oxw3Nxfub3SY1tYqVYalOpy0LblxlyeE5L"
        "+ivNteXQmPg7s3h/q+ztVp7ltYVL+tV8Ojc1akvpFSpyRUpqefL3Wl1XRLBJW+CN5jaJ7KxOPLGSLWvNuWfi2nwntG0dP+lo41bh"
        "0S72zp2raDYUtKt7BUKNy40VBzfKk5tpZkpPDXdpRfqYzT436lqG3K9pCUpU6DU4U85apx6rC/SzjHTyZ6J8ON0cXdxz2BQ5rTb+"
        "j1IV62uzXM3/AEI8vRTljpyr0y2lg234c8CNs7QoWzo2Ebm8ppRV5cxU62cYbTxiPyjgrXFOM6bRTFJmbZPKvl6z4fnPo721NdJE"
        "460jljtM9ev7vmvs3aG+NzUri807Z2u16FzKdVTttPquHNKbfRuPo8Hovpazwt1idW/0zUtNnypTjqFlUpQ6rrzOXTv5Z7n1xpaD"
        "OEIcjjGl2Uk+ufgdesaTQ+ju2u7eFxRmsShcQVSE18U8pox7/wDqFqsXxZtHHJH/AJTv9dp/Rr2mg5J/28083yfLHYt9uLi1vnTd"
        "B27SdXUtQk5Sq1u1GGGsvPaKWXn5m1u2dC2fwZtKVvo9pa6/qlGDp3G4b7lqOc2lFSowlmNKEZZ7xcmop5wyRtO4Cba2jrW4tybK"
        "0ynt7ceo2dS3fhNK255dHOCaapyceaPu4j77bXma66tHUaeoXdle287TUbaordUOTKckkpN832ly9XF9H1aeCUze0+k43SmXTxtF"
        "Y6xPeJnusXAODc9sl9VPNaPD08/7/CVNve0JuSe4dPuP8o7uNm4tToV2pUqsu3Ko4x6+nVeR6KvCmy0Pjjom+9HtlR2zqltcXUNO"
        "5festRTUatPr0UeWXPH/AFn6ER7L2j9SU7adfWZ31xXfNUjGUuaEG8qDXLL3cNYeM9X083OevavPY3Amyu71wt69XcFKNrFZiop0"
        "akazp5zn3X+pHhXl1NLx3jr1/v0SXGdDhtjxWpWK23iNo6bxM/huxbinvn6833cwqtqnG2UFifPCGHlLHbPb8UY/t/cte0193Fnc"
        "RtakJOMZ1Xinyrya7ZfYjfcGq1qupXOoyqzjRqupOjyppOWWk0/PDwml2ZZtB121t7q20+7qOH0qrGPNVfNTqVUn7qXollv4rqzy"
        "tWZnmq2XgxYMOmpi/wCO23p5fr0bjaPvOpqMamoaLc15RpNRuLajU5llrr4f4dn+3q7zY8XrGpbSqvXM1IJp0qk488WumHHGc/Ag"
        "jhpuNbTqWdtptKX0CvVqTqxqSy1Du18XJt46dMoynfuz47zdxfbWVKz1V4bt75YVeHmp4f2/7S7+fqqrxHgmPW2nNgty2nvHaJ9d"
        "vPzUrX8PrgtO9N4j8fLp123ZFvjjHfStnR0/U72dWaxTjY0YyqybxjljFNt5Zz9h3VL2x497nuN063fw1bXNOVKytbys6sbvw5pt"
        "SfaNWnFL3e+Jy7YwQw9I3doVvOd5GjbUebkqytaSpVab6pxWZNv9XzJA2Btupquj3VxZylb6np+bzT69J8roV4+9B/q5X8JMsnsX"
        "oMekzzlyZN/Dx3j57xH0ar49l95TkxU2269fF9JwYdwi3rLiHw40DcFSmqVxe20ZV6a7Rqr3ZpfDmTMxNx2rNZms94UWsxaImAAH"
        "V2AAAAAAAAD8s+4f8/aj/tNX99n6mD8s+4f8/aj/ALTV/fYFvN2PyQv+l/af7j1D92BpObsfkhf9L+0/3HqH7sAPugAAAAAAAAAA"
        "AAAA6Lq+t7Gn4lxWp0If0qklFfrLZS3lolao6cdTt+ZeTnj9p5Wy46Tta0R+L0rjveN61mV6BwpVqdaEZ05xnCXVSi8p/ecz17vN"
        "inEjTvp22K8+0reSqrp5dn+pkMRWU8+TyzYu+to3lnXoTWY1YOD+9YNdKylZ161Op08NtNP1T6/sKNx/Dy5aZY8Y2+i6cCy82O+L"
        "ynf6qqCcnJvKfkvMyXh7qz0vc9HLUaFyvAk30Sb+z+tL8TDI17m4k1SUaEM4dSour+SO2lbRjNTnOpVknldeiK1gzWwZa5a+ErJn"
        "wVy47Y7z3hk+/qtOhunUXKcUvEXd/wBlGLfWlqpYdaGH2fqz2y/ONyksyn3lLq397OtUlKX2E15ZRxmyTlyWyRG28zP1MGOuLHWk"
        "9doiPo4yuKdaDdOcJtd+V5RKe+NWVLYmnUoy967hSXziopv+BFXgU6VTMaSjJ93FdWdtxUrV6NOlUr1ZU6Sapx5sqGfT0MrT6qdP"
        "jyU2+/GzG1OkrqMmK+/Ss7uUJR5ObPVrpgRinhp4ysHikrqllwlCv8Je62dttcusuWpCVGok/dn5/IwInwZ002jeElcIbJu51G7a"
        "yoxjST+Lbb/UkXLilr/0PT46bTl+duPeml5Q8l97/YdvDeFDS9oVLurJQhOc6s5vsox6fwZGu4NZnrmq17yWc1Je4n+jHyX4Fvy5"
        "vsfDaYo+9ePynqqOLD9r4jfJP3aT+cdlqryrKnmlhtP7LXSX+As7qVWL5oOEl3i++TtiuTKj1fmcqdGpWrQhGPNKUuWKx1foipRv"
        "v0W3eOXqkfhNo+Fd6nOOMvwabf4yf7ESOi37f0qOi6RbWcV1pwXM/WT6t/iXE2nodP8AZdPXH4+Pzaw1uf7Tntk8PD5eAADPYQAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAI/456RujVuHWoS2ZqFWw3JZShe2kYSxG5lTfM6E15xmsxx5toirZO+LPjjsepKNOGnbghRX0m1zz"
        "cj8pJPry59fkzZRnzD41avuTgvxV1OWhSqWF9b31S4o3NJNvw5SbnTku0oNuM8NP7XRogOJ6TNk/38XWIj4o84849YZml1dtJki9"
        "e/h82bcRdn6/p9e4lK1uKqi1GNKf6SXnF/LLwRNqesX8dPuLOlRqUp1ZJuKlhvGenlhZ/YbG8L/ak2xxQoPSt2UrfR9ZhSS+m0ut"
        "rWUvOEnnkb9Jfie7iBwG0vXNLrahYVnUoRi6iq29SMnNY7ZXk0ULLpqzvak/OJb24F7YaXNWMepiInzab3Gq0rmtbaTGnOdedCVS"
        "rUlhqTSbnGP9pLy81lrsYFuXUacNLaoyjKlJ8uZtdEksLPqTBX4OvVtyXFGwvp1rmNPnjVh+bjQr8ydPleer91vPZpY8zbXYXDzT"
        "9Z2ZPTdesqOp0oLEqdzSpzwumXLo0+vXv06ehEX1+HTZqYaxzWmN9v7CW1ntPSk5Ixxz032iYnt5x67eb5laLR3RuW1jQsrW5uKU"
        "K2G6cOz5fsuXTl91+pbLPRa2obv+rteuYaPbyt6vhPlfLGrjMVPHbpnr/wAjZ7jxoOp+z9e6jR2vpteO1tQhPxZUpSlCnJuMsNrL"
        "UPdyvTHyMf2dxX0DYmxqUKtlb3Wqa3b+Nfq5hlVZyy4qPn7qcUl0XTsXPhus0+opGfH3/RFanPn1uOMcT8E7TtH7sN2jwH1TjbbU"
        "NG2tbWNtp+lzjRratUeJXtSUstJ9ZSfbHkkju3Nt3c3C3XubV5K4q3daNnUq6bBRhUqrpGMlLDg3jusp9cM8GwuNd3svdNaFo1p9"
        "hWm6v0al3hBpRckvOfTv5l63RxNlufWbOd9UqSq3F3RnR+kJdeWeXNZ9e/YzNZmrkxTNo7RMw66fDl4Ze2Sl42naGzns/aPV0zb8"
        "a97TdW7uKjrXHh55YPGIwy/giZKlxWtKcOWMYylnmS8skNbD3UrLR7Sn40qMOf38def/ANpEtfWNK8hCunyU+/N/Bnzxm1F4tbLa"
        "fitLx1+O9s3NaOksk0KNSrRm0ud04OTy/wBXzPNqtCpXpq4nUb6/ZlI8FLd8LPSsUXmFSeajksP0WPwOh6s7mClTnz0nnovU66jW"
        "ae+GuObbzt+fh9EDGDLF5vttG7lQrwt60MrpJ4XTK+Zg3tDcNqOrbWnue3sPF1PTKM6tVW0eepc28Yy8Smo9nJRcpQ+KwZnCar1P"
        "f6JNGVaPcwvdJqUcxlOjJyivKTxnDXyPHgWsjFqJjf5eu3eHfLky6aa5cU7TDRTZ/FfhNc3/ANM0zdWu6td04Qb0+hoUp3MpYWIx"
        "fMoLplc+en4F31y13J7RG4dLm7aG09laTSnT0nTncwq3Piv7dSskuXmfd9Vgj/cXDrT+CfFfdOj2sIWenV67u7aEejrUqrc4Rz3f"
        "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"
        "vC6ehSOK6jS2tyYq8szHxb+Hp6vT3OSu0z18tvH1WzhbrWpPcN3rl3dVuSjWhShJy92vT51GXTyS8vuZuTsndVO2VSrzvw6lPlcY"
        "dVKL6LJpdpF6tC0Czd44ePVrUYxk2s1pRa5uVfCMW2v8Scdk7ipUVTq1rpKhUzzJPHKvLJpPj9smPUY9RjjaYhtD2f09c2hvjvO/"
        "X9oZ3xyttM1DaFxSu7qFtTryjbRrVWkuabSguvnzYNDd38P43F/fX9l4tPQ6NeUKFGa5q3ImkpdXnDab9VnHkb4azrVrqulzt7yn"
        "SnZxpJc8sYwmsZ+PxREPDvWdn2ctTr6raU63Sc7eNb7FGLlLlUX5vL5sNPPVEr7LzfUZb1x25fGZ8PlEefqm+TNgiLU33jtt3aS2"
        "m1KlXWa1xqlJ3NSVNVbepDmSjTS6OK7rlfT1z8z0abtzU5aba6xaRjWoy5ZzuHNRVGNObUlKU30TksZ7P18iSuKmlWF/q9TVqtO3"
        "sKdKo407l1WoqEpL3opPM1lpNJNdevcyXb+69s6VvO6vb7RqF3eW9/c6fptv4birGjiK8N0pdJJcrxJdHzM2rlyxelafWfD+9mLO"
        "mzam/wBnid7T138Zn1ZtsTXbG/0O1vVqMKVvOnCVPnlluXksevl09GSZR4i2ttUp6beXVWyvHTjNUK0JU/ETSaklJLKaaa9TG+I8"
        "9rbxqW9XTre0tdVpUaU6crV8ipVYxeHy9O/4N9iHdrcQ9x7o27rFSpomp7iVaUadW5dGdeNqoPr4U12/ov5dEUXN7I4NTS8+8nff"
        "ptttH4f5WXHlyRjr7+I3iPHo2Tqb5p1lG3T5KmeZPPTqX7Td50bP823FqSaWXjla8zWOjr2rWulUq1za+OljxKlBPmpSx5r5dWXj"
        "bu/Y3dSnS8TnSfPKpN/j80a31ns5n0vW9Zh1ramWNrRt6NkNK3I514unNvkfVszfbN54dSb5sZSkm+iz/wC2Qjt/c9q6clKqpNxb"
        "jUh18+xmGm7o8S2octZcviOEvV/HJTrafJiz1mImIiUbr+SsTt5IK9vmxno2q7W3Jbpwr141tLqVH0SSXi02/j1qIgHSeItWvXoz"
        "51SlXdO3p2kG0404xWWvnhd2bQ+2Bbf+JHDa3062lCjWjrNo6dWaziMYVFJ479pMwLhH7JmzoWbu9cq1dXmk+aFSq3zSkv0XHCS+"
        "Hf1Z9Pez3tDpdHwbHj1O82rNojaPDfeO+0eOzW+fJlrqJ9347MPtN7Q3Tq95Qv8AU6lrp9ScJ1PA61pYjjljnomlgvvFnh3tjQqF"
        "zd7a1+rqN9dU/pdaVT7FSWOZpNro8ZX+t5Gabk9nHbsqNZaBoU7FU1LlqwqVPEi/6WU8Y7dGiJpbWuNvVqdlq8oR0zGZ3VTMnKPM"
        "spR6cqbay1l/Ika8SxcTjkx7xHhE/wCOi8cD4rp8eaJ3muXx/wDL03/Zw23b6jfU7eVOlWq1qlNSc4xaUUl5/j39ScdjcMtY1xRp"
        "ytrh1aShmDfNhPsm+yaS7HVLidtnhHZaNKw0q23Dp1WhKeKHKqjmuvKpSbUotLPVJL5nTde3xV1uw8PQKGi7bUKfOqt+nXknjEY8"
        "kXFZz8WmRmXRZrW5a0mfksnF/baNFWKxi2m0dJlsLtfhTp+yo3Oq6/qFvZadb+8ru5qqmqa9cvCXkiIuNntGaxuSP1Hw5tLp6RGp"
        "GhLV6NOUbi4m2l4dCKjmPM/05dXnovMi/ZNzxq4573sYVdSnffSHzW9avJTtZNds0ElGCWW8tdOnng+jvCrgFpGwKdrqGoShrW5Y"
        "Q9/UJUlTp05Ne94NNdI+a5nmWPPyJLTcK1M5IrkrEVj5/p4tL8U45qeL/Fe0w7vZ42Vr2yuHVpQ3JqFzeavctXFelcVXNWrcUvCj"
        "lt4WMvr3bJPKYwVLvix1xUile0K+AA9QNRfyq15XtPYn3oqNWVJVrnTqVTleOaDvKTcX8OiNujUX8qtZ17z2J96OjSlVVG506rU5"
        "VnlgryknJ/BZQHwRby8sBrDwwAAAAAAAAAAAAAAXfZ93WsN2aLc29SVG4o3tCpTqQeHGSqRaa+KaR+pBLB+W/Z1pW1Ddmi21tTlW"
        "uK17Qp06cFlyk6kUkvi20fqQTyBUAACjKgDC+Iez/ru0+m20M31CPWK/+ZD0+a8iHMYnhrDTfX0NlmskR8T9sQ0u8jqNvDltrhvx"
        "IxXSM+/6/wBpT+NaDpOqxx8/5Wzg2vmJ+zZJ6eH8MLpuMZ5lh9OuRKvzyxHGO+Md/idKj4q9Eurycqjhb05VZvlUfNlM3XGYiZSl"
        "sLfFKpbQ07Uqyp14LFKtUeFNeUW/VfrMK4iahSu90XtWlLxoJxpp0/eXSKT7GLW1WpW5q1VNup2prtGJ6YyT8uWK7YJPPxDJqNNX"
        "T38J7+KPw8Ox6fU21FPGO3g6oX9vGShUbpRXXmmnHP3npqUaNxDDjzRfVNP+JTEZU3GUVUi19l9UeKVnUsn4tpPEG8yoP7L+RFJT"
        "aJnp0dzp17Z5hPx4rooSeJL7yn1jTjNeNGdB/wBuPQ7rS6pV45j1k/tJ/onOcZS6v3vmjj5Od+u1ocqLVxHmjKMo/wBl5QlHHXMV"
        "5LPmeaWnUYTcqcXSm+7p9Gco0K9PmarKUsdqser+85dOm/SXojHlf2eZ+foguXL/AEZdup0xuqkWue3nhd5UnzL/ABOxVVUxJPp2"
        "Saaf4CJcTXZzUlytvrh4xL9pxksyksN47v0OxQbzhYa8n5nFNNOLyvVnbZ138nCnT8S4UY/bm1FJfE2K06zjYWNvbx+zSpxgvuWC"
        "BdtUI3O5NPp+UriC/Xk2CRc/Z7HHLkyesQp/H7zzY8fpMqgAuCpgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUyiw7z3rpmxdFq6lqdV"
        "xpQ6Rpw6zqS9Ir/3g1y3B7SO7tcuaq0G1o6TZJ8sJuCrVH8W30+5L7yscX9o+H8F2rqb/FP/ABjrP+PxTvDuC6zicTbBXaseM9I/"
        "vyZB7XNGNq9saoqfNGkrqlVce7hywlj8Y/rNN77QL3e19Uo21N0LKzpycIJxShyv3lFPzeUv+HJMXFDee5df0+yW4tTne0IynKNN"
        "04wjCSjnmaS7dDGdhz2tqN1U0zXtx1Ntzuac6lpqUKUZUIVZL3fEyvdjlvq8L4royiTxHBxrL9pxfDW0xEc20de3ns9NToM2jyfZ"
        "p+K0Rv8ADvPT6IA13b17ru6FZ0L+jRoWKlCnTjyVISl7qnLGMN9IrK6rDwSLb6Fq+gWSjrFpVtbanHMb6nRnVpvCz73Ll4+Pf4Mb"
        "94V6nwj1uFC/sZUuZOpQrUH4lCrB49+nP9KDyvjHplEn8MtwXGvaRV06rdx5qMH+bq+9GUMdWn5P1SwW3UYNJfFXS63Txesdp+7a"
        "Pxj993Gjy6jS295pcs1ny7xP4SiipvSdhoVSlG6pahTqvMK9lWVbkjnpFr7SefJxRgu2b3RNQ3TCGsyjXtqV5CNC3m5dKk5Ny5ks"
        "Zgu/K/N+iM33Vs3RL64vr7TrynaUklUnUoNypYi31T6NpOLeG2RRxJ03U7zb9pr9pexua1vWnKrCnTUFbRiliUml0b8k8+Zh6b2f"
        "0GhvbUaC9ome9bRH69P0XjhXFdXrs0U1VY5Y72r8unT5pA9p6tsija1qugadQlONOk76Kh4dOs/E5pU/dSajKTlJuLTbS69yE94W"
        "VTW5aZqGnxjXuqls4zmrqPiTlSqTpQTp5zhwpx96OX6kk8BeFlnxT0OOrbuuLn6tq3ng2enWtfw5X84P36tWeG/CTeEo4bw22ken"
        "jtwvsuGOrWVfRa9pew0x06qo0Kko206bqNt4eZLlnOTSz70VglZ0/PMc0dfL9I/RlZb10uaLaKZ2rG+/nt3n+90KfTdZ02jKveTu"
        "LadtNRlDEqk4rGV1XaOGn95OfCzjnDhfbWdKUbWtY16Pv2FWhnpNYl297t1TT7/M9ej7n2Xf8Mr/AEWveQoaxZXK+i0PBirbwW37"
        "ksYa5u/N1XZdM5UJbu0bWbTc1W32lSd1t+dJVLeF7irG2bbjKKk+sY5i2ll4TR7xo7bcunj4vFLX4hS/xcT+528I/jv+HVL3E/iE"
        "pUbd7ZtlO01W6/8ANQqU8ZcEovm6fZfNnp190xbg7T2ruanq2kX2qXNhfW1OpUsZqq4uXJjq0+jy8rlymk89cYOO090atS2xXtIW"
        "FhZX0IeG7i51OjCLljo4uTXn16IxC22Tres6zcanYVdNp6rJx8Vwuqc4YUcOfSTw2/Xp0Mu3CM16xGTFNv8A8zt+iEzcU4fMzaua"
        "sR4fFG/96JT2jvi2k529auvDVVU008Pp5/cyRbPekLa1qte+oPCcXj70QLHh1XsIU7nS9b0u35VNVnfalGdOdXGW8qOYpvzx9x6o"
        "Xtx9C+i1926FRuM5k6Mq93Gn/wCimnP8UjXGs9hOIajNNsOCdpnx6bfVXdVx/TTvS+SJj0ndnXFffNrVejaFb1Yq5tpSv7tueX4k"
        "k400/wAZdPgi7bZ4g3G3tKhRtbmLwuaUUlLlk/NZzh5IYs+D15e6vGpaVd17qurmTr1qum7dqUo+iUZVpJfwXTBOvDP2cd2U3F3u"
        "ztR+jy+zG41WlTqJvt4kaeOXuuvM8k7n9itVTDjxRNa8vfe0RvPj033/ACVnBxPDzWvO87+UTPT9GQy453mjadVtIajC8nLHiqDj"
        "HLfrJrOF8O5DvE6G5OILrUNI0m9u4u4pyd1DpSjJpOUXUliPLhN4b8zbXbfsz6rbXDrvQ9ubVpwS5rirm9uH/acpP3f/AFEo6dwJ"
        "0KhGnc6rdVdYqRXuzrSzD5xWWl+Bm6LgGHQZYzZ8/NMeFev5ztDn7dktaLYce0xO8TPT8o6vndpvBKrezp/StQjSuprwfq7RFK6q"
        "qn1ylPpThnr1XN3J84aezhs/b1K2urqxt4SpuPLG8qrw6OWkueT6znlpeSzhJMmXfGpaHtapVo2NCgpKT92klF/OT/gYPpOvKvo9"
        "bcdxbKtaWs5ysoJY+kVVmPi9e0YttR8ukn1byTubiP2TFP2evLE/WfnPh+DKvXVcc1VK57c9+0RttEf31bacIeFllsy3lqLpU3fV"
        "6cYRlGKXJT7pLHRJ/AkxGkPCDjhr2g6rCrqt/VenXC5YQrVZSpwk3nCz0eX3x6s3A2lvGw3fp6r2dReJFLxaEn71Nv19U/J9mdtB"
        "rsOqrtTpPlL14zwPVcJv/u/FWfGOy/gAmFaAAALZuXbWl7x2/qGh63YUNU0jUKE7a6s7qCnTrU5LEoyT7pouYA0rv/yRXs+Xl5Wr"
        "UtO3BZU5yco29vrE/Dpr0jzRlLHzbPP/ACQHAD+p3N/fH/bN3ABpH/JAcAP6nc398f8AbH8kBwA/qdzf3x/2zdwAaR/yQHAD+p3N"
        "/fH/AGz4favbQs9VvKFPKp0q04Ry8vCk0v2H6nT8s+4f8/aj/tNX99gW82T/ACf3Aba3tG+0FQ2fvCF5PR56Zd3TVjceBU56ai4+"
        "9h9Or6Gthux+SF/0v7T/AHHqH7sAN9P5IDgB/U7m/vj/ALY/kgOAH9Tub++P+2buADSP+SA4Af1O5v74/wC2P5IDgB/U7m/vj/tm"
        "7gA1b4P/AJNrgfwW3nZbq0fQb3UtasJqrZ1tZvpXMLaou1SNPCjzrum08PqsPDNo0sIqAAAAAAAWrc2krWtEu7TlTlODcPhJdV+s"
        "upR9jzyUjJSaW7S70tNLReveGtqiqc5Rl7rziSa/UdN5Dx5U01zUo+9JPz9EzJd7aStI3PdxXu0qsvFprHlLr+3JZVLm7pY74NSZ"
        "sc4clsdu8Ts2phyxkx1yV8Y3eV0nKGXF9Fnp6HTHPPlvp6eiMjzSttDUklKpW6JMsEnjmWOvTCx0RxavLs9sWTn36OVKahjm6uXQ"
        "73JY92P3Hm5HGWGuvovL1OyMpN+/jr5nR3mPF4q9KVtXVzBJRb/Or1+JcIy8SMZJrGMopKCrLkwnHqn6Hn0+cqdOdGp706MnFNea"
        "8jpttOzmfij5PZhwm30T80/IOTbeMZfR/E659ZtdW2st+vwKyk+ZYj8OnY5eWzk2uVe7l/gdTg5vPM159zsX2cfrZRxXTPf4B2Vp"
        "OOJJZaSy+vc51aDw3nD7vPmIpRfM0siq1GUYxw33eTv4Ou/XovWwreVTd2nR84zcvklFsnRdiHuFdB1tyyqYz4NGcm/nhL9rJhRf"
        "uA15dLNvOZ/ZROOX5tVEeUR+6oALIrwAAAAAAAAAAAAAAAAAAAAAAAAAAB49X1W20TTbm/u6ipW1vTdSpN+SR632Ik4x6/DULmjt"
        "1T5beCjc3jzjm6+5T/Hq/uIbi/EacL0d9Tfw7esz2j++DO0WmnV564vDx+Xih/d24NQ4kbmlcXVGtToOfJSt5S6Qp+Sx6+bL5Y7G"
        "t7e1jyfmp55n0zEuWn2cKdWU6ajLK92WE/mXqpJWFKm66Uk115uzf8T5nmmTXZr6rVzzTaestoZNX7ulMGnjlrHaIQ1xh2bW1Lb9"
        "jbW1SHj1r6FLxHFvlhKM+dpfCKb/AAIs3ltW30dukoRrUavu01F4dHHZP16dPuJ63puKNsk19jr9ldF8UjW3fm5ZT8W6VaTpOTlF"
        "yx379vkY3vbWyV02GfhrM/WUpodPtz5797R+UJS4P8edk2XCLc2z+K0qd1pegQjV07xYuVavRqScI0KP6Xiwn0jytPlmuyiyAtH3"
        "3Qtd819N0DS9Xtba+qOFhRryVe8+znlkqcUpPGeq64Ih3NWvtS1/S5WFr9Y6jRqu9jR51nHl36Jxyn5HOW5N6cO+KW1N4appfPU0"
        "rUaF6rWNdUlWlSkpODqJNQcksPo/kb/4Zlvn0eKmbrt03+SpTw3Dec2Wu/NPby3/AO0kXrdO/uKE5KVrcurTU1LmcG44lKcY9n1w"
        "s+ryRxbbY1nWdVs9tale09OtW5L6TVny0FFy7vL97OVjPY2t1riLoHtF1dE1bXtsaTsy+ufEubnVNMuJ1arto5SVVpQ55PDeGm+2"
        "H3RrPxlttLe5qVfa95Uu7ClUzRq8r8R0847N9JJpyx6Evqs2KYjbrKR9n9DrtJN5vtWk9Z8dvWJ7fn2L/Xb/AIXUrPa+nxq16ume"
        "J4UIPNX3pycpLl/ReV2+BTT7LXONmqy0WdWpZq5VtbXFSPvul1Sh4mWsOXKlh9llsjziRXS0q3qVp1PEThUlcyhKFSNJY5cxaTXM"
        "+ibeX5LGD0bH3K9p6BWjCrOM7u5jV8SlJpSXI04uWerxhr5Hnj5uSdRt1hPWz4cmeOHY9tpjrKUeIPs2azsG7ca2u2Va4ilG4peF"
        "yqcebEZZi/eSbS8nhJmd8Jtm7UoxhQ1WNPUacYLN7ccrhOTaSpr1j8Oy83lmH2e6df426hWpfSrWi7KzlOULmp4dWvSyswp9Pfl7"
        "rwvVr1Mo2JuO10m/jKlc+FUqQxTqP3Kkenmk8ZXrynvg1Xv4vyTtaPLv1VD2grk098elveLREdY8In/psZZ8BdmyoY/yT0KrHvyT"
        "sqbjn4LHf4niqcO+H8ZxtIaFplBeO7erTo2nh04Nec1hcy+Px9C07Z4lavZwpwlVo6lTml7k60ed/KSS/WjJN3apLWdI+m2dq7St"
        "Ty6ta6owq80I9HDEG5t+nK139Biy6iL7Xy22/wDtKoZaY+XetI3+Sx7E0rYTo06M9uaVdXbr1adra1KCpcriuZqLmm2nn3Y4zhPy"
        "RMm3dI0ipToysdJsadOUU6s7ecKipzx9lYXUhnaGmqnXq3XLO21KFSVOc7+pJqcZRWZx5X0kl0Uk1hdH2WMg1vig9qUKlvpkbK4u"
        "qzUpRs+dvKSWZSllZwvn+J78Q12LBW2TNk2iPGZlhYMNrbbV+kJo1SEdJ02cqVKhcXrWaNrcScabf9pxWV0z1MI3Ru3X1CMKdTTb"
        "SFLncLC3lKr9Lbj7tOdPlTf+spJLu+3SH7u43hveup1dXrWFtU6unbe7zL0cu7/V8i46PwVd/OVw43Mpwi4xqSrS5fiu+Wma6t7b"
        "aPHk5NPjnJPy2/n9Fg/0bLenPktywyK03DqP0irV3dC3vKdRKpStY3Xjw8dtRUPB6eJLlXLFtuMcN465L/V4i3G56stM02UrytOX"
        "0eFlYdIRfbk5kvex2fK/wIu1LYf1JWpJYjcQk5x/PNYz0yk/VGGbc4s769nniFO6Ws6Zfbdv8zo076zhzNQWZ20ZpJ02o5aaeJdG"
        "10aLHw7j+m4raKXiaW8vD8Hli4Vltfkw2iZ9eky2r0HgFbaFpF7ujfEaWo1LSjKvS0hPNFNLMVU/p9ce729cmsvG3eENKsbHQ7Zu"
        "PhqUazpPGI+a5UvN/Hsjc7VuImn8UuAFrujSG1p+tUqEqfP0cc1lGUXleTi0fOrjbPUq+p6hqsoTemWVyrOrXhFYhUnlxUmu3Ny9"
        "G+nRntxm216469tt/rv/AAufsPpsf22+TUztNZ26+fk9ei7gvKlpQk7qNOhTlmjGXlJdc49SZ+FXHiptT6HVleVJUaam4N0uaUc9"
        "fCeOsoSfXH6OU0ada1r1WrttqhOtScJRlJWskqtZKXWnD/Wff4IlbTKsK8I08qnCliUVTeMpJf8A+Z+BVcdsuC0ZaTtLdOt0Om11"
        "LafNXeP53fVDZe8rTemkUry3/NVeWLq20pJypNrOHjuvR+ZkJojwO4qalpmoWVKtX+jzp0punUac1XWU1Tn16U8Z69cdDdHaO7LL"
        "dumfSrSWJxfJWoS+1Sn5p/wfmbI4dxCuspG/3nzVx/gWXg+eYjrTwny8v7+E9V9ABMKoAAAAAAAAH5Z9w/5+1H/aav77P1MH5Z9w"
        "/wCftR/2mr++wLebsfkhf9L+0/3HqH7sDSc3Y/JC/wCl/af7j1D92AH3QAAAAAAAAAAAAAAABH/FnRvpGm0NRglz28uSb/sSf8H+"
        "0iyGWl1wn1+OTYnUrClqdhXtKy5qVaDhJfM1/wBU06to+oVbOvHFSjNp/FeT+9dShce00480Z6x0t3+cfzC78D1EXxTgtPWvb5Om"
        "c5Tp48uyR1S5muVL5ep2qtFvPVJeRWM1KSaSy2VfussdHndFxj2656nKDy+VtZxnJ3VU1FxSyu+TrSisPvJLsux2dt9+6q6t90vP"
        "1PNN+BqNOWFy1ouD+GOqPVTjl9OqfkdF9BJ0Zx7wqJ9PPPQ6T5uaz12d8VySSXl5/EcvN0fVfALrU6Nt92hhQfuvr6HLrMkpSSw1"
        "lrvg4/aksJvHc5tcsUl1n3OE+aT79P1fMG7n05G31fx/YcX7rWVltZb+Ik1LHf3e+X3OLqqWE+nzOXEJL4QWTVPUbxpLmlGlFr4d"
        "X+1EkmO7C0p6VtizpyWKlROrPPfMuq/VgyI2lw7D7jS0pPfbf69Wstfl99qr3jtv+nQABJMAAAAAAAAAAAAAAAAAAAAAAAAAAAFG"
        "so0sueIEdb1PVtUr1oyauaqnzJtxfM0kl8FhI3TlnHTufO/jtsTVuE/FbWatajJ7a1KE7jTasU1BSb5pwm+qzF59HjD6rtrn210l"
        "9Tpsdo+7WZ3+c7RH7p3hOX3eS0R3nb/KXtG3XY/V8VG4k68lzRj1WV8y37g3rCzUvpFVyqyXRN9l6s17obvvJ6Xaws5fStQqe7Tp"
        "2kvEqyx15VFPKS/wMVud46tqtxOxpQqzqPKdKrFqpz57NdzSv2DV5I2rHwx038Gx9N7vbmnvKTd479+kXMlCu6saPelnHdd2/Qs2"
        "icI9W45bMq6jtmtZ219p1WdvVhcyap3Ly25c+MRwsYWGsRfXqQ1vC81XSXLTZWlxRuLicacfFh05n0Ucp48+3fBsrp2l1OHvAHbu"
        "kW+pTtauoqpqF9Oi2p14SbjTTxn3enN6YfUt3C+C/Zt82eNoc5r5dTnx6bDO0zKD9F9lzjTsXdn17Y6FpOtKg4upQsdRoXNTEXzJ"
        "+G2m035fLoRdxi1vcO4tyVtGvNDvNv6hcctOdtf03TcajSbliWMxWM5xhLJPGmarX0WtQvKlWpVu5J1VJ1ms01JtS5l168nL545k"
        "mZvDfmkb9qz0PiHbUtb0GnU5YXVdRne6ZOcvcdOolzdF0cOqbysdOuwdJrMVtqdohn24bn0mO0UmLx49Np/DrO/5NVNT0LXNubX0"
        "uwldVKtHllSs8wa+kvLbjBRzlRzLGX2kZTpHBzXbzbEtWs6FOvcTo042luqvvU6r5ZSqqUlhVYRUlBeblnyR6faD1HXeHHErRtra"
        "/qP1nYWlSnX0+7nLlpVbSeXSlTWOiz3Xk01nGDLKPGu+07Y9Cxsq8KNvWqyrR5qUW6cnHlc0/LHX8TPzRTHmrv4vXTfaNfpJpjt8"
        "MbdP56bz8nbwCsNFvXT/AMqLV6pVubSUlGvTjUquphpOpzfafRRzLqsEI+0TtbT5b8tobPtqdCzvJyoztKUUqHiwxLxUksQjh9V6"
        "x+JaNQ4lXlHcmu17SncTh9Km1c0YuSVOTy3j9F55mn8S47P3JHV67v60ZydLmoWkKuHGM281KkvXCXQmNJitkvNIjaqI1s6bTUrl"
        "pb/cnaIjynxTx7NHCOx0HUK2sXU+fUri3pp3Ek4QpqL5k4QfVNvrn4fcZLxD4b7Qr6vdVLHTrmx1G6crmU7K7nCLqP3m3D7ME+rW"
        "Omc9uxbdm7xp6PpWmXMVKCqUnUrV1LP2s4/BYX4l83PuqhOjGFNwdOnm4o1ZxT5oSxmGfTs/PBG/Y8mPU2z0nv8ApHZ0nS6fNMe+"
        "jffzYRwj4Pbq3/uu60rRdcsp3tBKpGlqF67evViurcPcak49M4fZ57ZJuuPZe4yWsWqNvTuZZ+19b0038eqWDW2lxHlsviBa6xpN"
        "V/TtNuoXdKfO3Lli+fHTycVKGH5SaPqHv3jHabc0LT5aYo3erarbwr2lCXaFOSTVSfw69F5v72TWrz6fR6b7ZqZ2rEdf75z5Nea3"
        "SWw6mdPh679mk28PZ/3vtOdnQ3DuO3tal5JZtLW9lWuHT/Sk0opRXlnPV9s9SQ9H2RZWOlWzp0VCUPchBxw4w7d/X/EyWel1r27r"
        "avrNz9O1CtJznWrNZb8l8Mdkl0XkdN1rdOFNtxUXFNJR7I+bfaDjmXjeebRHLir92P3n1n8uy6cJ4V7mm9utp7rroFhZ2MKcfDjV"
        "r5bUc9vQy6116x0Kwr3U5RjWin9ldn6kcaPqChd+NJqUUstruvgdG7tzWysajuqsKcVBzjFS954XcgtFq7aeY93HxeCR1+l2rO/Y"
        "31vbbt7irc1XZ8r5VXk1Tcpd+ku7RrJxuv7TdquLa9r0a1pPlhaxUE3Tqr+bqp579+bGcxyjp1iu93boratdKrOjbUPzVlJc0KCi"
        "svPlno2/+RZIVKO4NQ+t7qnJafTXLa26jhJLGXzJ/aT7/P4G0uH6SdPMZMk/H3+TWVuJ5KZveYOm3ZsdwX9omw/8C7PhnrejfUuo"
        "2un+BptbTpu5jVlRamnVj1dNymn732cy8jJLHgRtzUtE1e53z4VpLXvs20qvJWoxeORp91NOKecevk2a/eyDY6bLdO8d06hSjW0/"
        "R3WvZY9+NSp4rjRpJ/0VLMvi16IuPE7i1dapqdXV7u4rRryhz1aPiPlSSeMcvRR6+vnlZLhxH4s1bZu8RHT8+vy36L9wnh9tde2f"
        "BM0r0tM/+Xfp+v0endHsN6lZVfpmwt1Wm67eCdWnpV0oULmWP6upFunP5e7k171XVrvY9a7oanC50u5tq3hXFC6punUpyXuqk4td"
        "/X5mwPDzinXq39tKhWXPP+YqW9bCjlptcyfT1y+qSfT0vHtNaDYcTOGkN+Rt4Vdz6A6P1k+RYvLKUlGnUl5SlTk49fSWH5GFMY82"
        "87dWxtLrtbpclcWpvF626RaY6xM9I326TE9vPeUbbZ3lO9vKdtfJ21zChCc+TtDKyu2Un07GyPA3ivfaFUhOm5VZ1HmcJZ95dOk3"
        "6Ywu3Q0wsNadGzpyoOKq1KkpVJ+vl/7+ZNPDmtda1f2VG3U40srmcZdW8de3q+7+Bg48ltLeL06LLxThuPWaW1dRETV9NNubgtty"
        "6XSvbV+7JLmg31hLzTLoavy4xvgtT0DTZWE9Y1fWLmjZ0rCFVUnJyklzOTT7Zz26s2fTybH0OtprKTMd46T83yhrcNNPntjxzvWO"
        "yoAJNggAAAAAfln3D/n7Uf8Aaav77P1LtZXofJfjx+Rs3drXEjWdW4c7n0GO3NRuql1SsdanWoVrPnk5OknCnNTim2lLo8YTWerD"
        "5gG7H5IX/S/tP9x6h+7AyT+Rd42f/UWyf/zrr/8AXNxPyf8A+TpvPZV3Lqe8t363Y61uq5tJWFrb6XGbtrSlKUZVJc81FznLkivs"
        "pRXN35ugb0AAAAAAAAAAAAAAAAGGcQNn/Xlt9MtY/wDnaMesUutSPp815fgZmDG1Gnpqcc4snaXvgzX0+SMlO8Na6sHRly8vvLpj"
        "0ZSKxFYxhd8Etb34ex1dzvdPjGF2+tSl2VX4r0l+0iqvbVbatUo1acqdWD5ZQksNGs9Zocuivy3jp4T5tj6PW49ZTmp38YUVWLXL"
        "FKS+PqG1USXLj4nROPfC+ByTy+XKSI9IcrtUnDKXbsnkphTwmnLs+pVQUnlJ9FjqsFFOMZYaSSXQOBr3m2n18w8xxJ+bw3jByjNt"
        "prt+wpLEm4yfN8g48RNS64Sj2WfMp2wubz6peQg+VNpJdPwEXzp56Jd8g2cF73RdUnlsvW0tBe4tepUHHNKLU6svSC7/AI9vvLTS"
        "ozua0KNOMqlWbSjCK6t+SRNuyNqx21puKiUrytiVaS7L0ivgiY4Xop1eeN4+GO/8IniesjSYZiJ+Ke38sihFQikuiXZLyOQBs1rk"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAUfYiDibxU2xcancbOr7flvG5VKVW5sIRhKnTjFNtycuzXqu34kvy7Hyy4urd+2eI+89OlO5"
        "06/uLqpTqz8Rw8alKXNCefOEo4eV8UR2uyzix9t4nus3AeHY+I57UyW22jeP736LBru7NC25xN3FcfVf1Xo8FOtpdhaXTgrWLa5Z"
        "Tn1c8OOOXOM5x079XCPeELrWqutarUg51L3w5zqSTfhReXDr5Ps337GzPs3+x/tff2z6m4uJGh09cubucPq5zqVqDpUIp5a5Jxbj"
        "OT6Z7qKa7mZcZfYM2tvWz0r/ACKqW+xa+n0fozt7a3crW4p5zmcU01UTb/OZbecPOFiProrWxRasbei6f63w7Saj7LMTtHSbd46R"
        "4ePz9WkfE/inZby3tGdpa2tnaQqRcbe3hilRlTUpZjHzbaXU2N1mvY6/wm4c6tRhUqyuNEjauvb1FHE6b5ZKWE8Yy+vlkzLY35PH"
        "b+0tp7mWqaitx7m1HT61pZXFSj4VCxlKLw4JttybwnNvKjlJLLzrLwX4jW/Dy71zhFxJjX0nSKV25Wl3Wpy59Jun7rjUXfwZ92+2"
        "c+TyNXw2+bh8172id/wlgxxzSzxSmXDvGOsbfPv18/H8dmM750GpqG4qNza39W1lZydWtcU6kcvHLBKM1HqvsJTllOWM4SPVUs7v"
        "S7udhTjcVL+jGdx9Nh9ujGbzlNd1NvHT+llehPGtezpqGtpXWhXGn65Y1mp07uwvqTt1F9MqL+z0x0TwsEPalvzQeH2+qmn7gtp6"
        "99GlOlU0q0rN1KtWMmoqlUWc03Ll7voo5RRsOkz+8ikRLYk8V0OPHbPXJE9N5jx+nhutfti3ljLavBipqNrGWrVNOvacOdKU1bur"
        "Hw3Lpnvlrp06kH6toF9qtfT9D0PVLjUKU6UZSailJSxmak+7iuywfTfb3so2XHrhxf6jxc0mVjr+uVKFxZW1lLwaug29GDjb0aWU"
        "+WWJ1JTTym54ksxWNcuOfsxWPszbg0WWjajqF/pOqU3Od1fKHNTq0pfzcXGKwnGUX69GXfJpcmLFFp/4wo/CuL6bUZLaWN4teZ+W"
        "09WuWv8ADbV+HFpRuLmzqRttVcvEhB5ypyagoRwn978+noWPUuFm7+Heh6Zc65trUNLs9bdappzuqTpKtTjjnfL3XWSfVLKeV0aN"
        "qOBe+9d4ocbNlWVwqWo3On6jRxOFNctO3pS5n2WH0jlv1PoJxf4P6Fxo2hV0HW4TjHn8a2vKLxWtqqTSnBv4PDT6NNpkrwrJWI55"
        "jp2QXtJfJpclMG/r8u748Wm61pdPTaFetUdrTjVp3FKKzy5TUUk+/kWLVOIF3c6FTcrqTqSp034c5vljhY5Eu6TWTZbiR+T64h7X"
        "r3j06hT3fYU6kq9rX0yUaVbDX2alKck8/wCq5Ii7TPYo4u7h1CqlsbUbSVaahSjcwjQUI46uVSckkuvxfoT84cU/FWY2ROPi9uWI"
        "npMIi2Lb3e/OI2k7d0yjVqVtTr0dPtofpuU5xi235pJt/BJm++695TsOL+4rW4pypWumXL0+il0xRo4p04rPlyxT+9kn+yZ7Dun8"
        "EdRobt3NO11XeUKMqVtG2Tdvp8Z553GTWZ1Wm05tJJNqK6tu4e0Z7PVXWNdud26FbTuKlwlK/taX2+ZRx4kV+llJZXfpnzZrT230"
        "WXXcNimniZik7zEfrt47f5ZvCtbivr5nPP3o2iZ8/wDKNq28LevyznJU7aKTSz1R55axS1RTlTqc0Y9cJ9V6dPxMPWz7uhOHjKpQ"
        "Up8rqtc0Uvl5MvtpeU9Et/DjTp1W8t1HhPr6+r6HzlFa0+GzckUw48cTWer3Oq7S5c6tfmi45jBPqkRPxq3tQtrCyUajoU6txyOt"
        "P9GKi5Y9Vl8pnsq1bVauKKc35p+7GJjllteOqb4oV76zo1LPTaX0rmucKMJc2HKKf2peaysZ5SU4Ngrk11Mkx0rO6p+0eeKaC9az"
        "1t0+soq3LPVdsabZwmvButSl4zoSwuSiknJSXf3spYfxLhvfc9bavCu/v52ka89Qta9K1oU1yxpTSjLxZQ8uWPX49F5ly3XplbiT"
        "r19rE6So6BZVo29GCqe/Pl6pyf6Tb5uq9SReF3AvWfaY3FGWrW1xYbRoQVveX2VGUqaWHRpPGHUl5y68q6vqoo3DpqTn1dKRG+07"
        "zDTFa9Jnw8EfexHCnq2xeIe28f8Amr7S6N7ZW9KSVWvClOTny+rzJPB59R2nGjTu/rKpGlbVEqbrUU+Sq8Popfot4aefLPTzLLvz"
        "hlu32LOMFrKhWqqyp15S0PXJwfhVqDz7k8dHJczjOGfPOMYJNvOPPDDeuhu73JoepbZ1qrF0az0dQuLOVbDfSDacE3l9vN9WWjjv"
        "DcuTLOfH1iW0fZni+PBhnBfrE99u8eHbymPJFfD/AG3a7Lqw+j3Pj04y5YUaiUm01FJOP6MZNy5uzwksk51Ly7vOFe//AKRSpOyr"
        "6V9XKFOK5ZXFapBU4Qa6PonLo8JLJEuyNz7Sttw2v1jUuK1vUWZUaDVN1V7y5eeaUY9U20+nvLHkbgbZ4J7h4rbU0vUKao7D0Ozq"
        "O40jQq9GVzK4Uk1KvdSbjLMk/cXksvHVEJp9DqrTNprMz38t/qneL8a0Wkx1x4+vb8Np36ev99GoO0uCFbU4+BClOpGKS8Op7rk/"
        "n/A2d0HQNuez9si713cF1bqpRprNOPWTkl7sIR/Sk32X3voZFqPBfi/oU39RWezq/ZQq/S69Nx/tcrp/qyc7H2UN0b1voV9+arpb"
        "pZTlK157mssfo0+aMKdJd+qjJvzyKcP1uS0ROLl9d4/JXeN+22biGH7Pg6Qjj2ctI1b2geMtrvzV/pMNK0murq0oTpYp0ks8kVL9"
        "P3uXr5uMvI31Swiz7T2hpWydFoaXpFpC0tKMUlGK6yfq35svJc9Bo66PFyR4tYbzPW07yAAkgAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAUZj+6tn2u5KGXiheRX5u4S6/J+qMhOMjxy4qZqTTJG8S9MeW+G8XxztMNcrq2dld1aNaKhUpTcJpvs08M6n1Taa5e/TqXbdkI/"
        "5S6plp5uJ4/EsNTT4Snmm5Up/wBh4X4Go81fd5LUjwmW1cN+elbW8YiXfDmbypeZ24UZe4st92zxxtbjPW6k4ryUFk9UKc4UsOTb"
        "XnLzPLefJ7W2jxVk+Vtyf4ebKKLXR5y39lM89b6bFrwpUZrzU4tPJ0ueqSk06dun82OZzFd/GHt7NdVh9kHBymoxjzybwku7PF4d"
        "5JN168KcV+hRXV/eXTQYL630/KxHx6eU/P3kdqRzWivm65PgrNu+yXNlbEo7fpwvLhKtqM45cn2pZ/RXx9WZgUXYqbdwYMemxxjx"
        "RtENUZs+TUXnJkneZAAZDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFH2PBqOg6dq1SnO9sLW8nT+xK4oxqOHy5k8FwA7uYmYneJcYR"
        "UIpJYS6HIAOAiXjZ7L2wOPNLxNx6U6erRpulS1exn4N3CP8AR58YlH4STx5YJaBzEzWd4GhVX8lTYUpzo6fxN1Sy0+Tz4P0BOaWf"
        "WNaMX98fuJv4E+xDw94G3lDVaNO63LuGj1p6prLhOVGXrTpxSjB/Hq15M2GAmeaeae/yes5ck15ZtOwY7vrYGg8SNBraNuLTqepa"
        "fU6+HNuMoS8pRksOL+KfmZEDrMRMbS6VvalotSdphHPDDgDsnhDWrXG29HjbXlaPJO7qzdSq4ZzyqT7L1x3ws5JGAOK1rSNqxtDv"
        "ly5M95yZbTaZ8Z6qNZGF6FQdnkFGuhUAYxuDh1om5Oedza+FcS717d8k38/J/eiOdS9mHTLu4lXpalU5+bMVcUVLH3xaz+BNoIHV"
        "8C4brrc2fDEz5x0n8tkpg4nrNNHLiyzEfX9UEU/ZuuLVONvqtnSj5N2rbXx+0QHxd2bX0Hf1zoWh6lU1rUa9tRsLrkt8Kj4j5pRy"
        "m8Saxhd+vwN8KsZSpyUWoya6NrOH8jGtr8OND2peXV/bWqrard1Z17nULj369Wcn7zb8vTCwsJLyIufZnR4Zj7JTlnxmZmdo9Ime"
        "7rqOIanVV5c194/BEXB72XtJ0bRoVNz2Ub2TlCVHTqrfhUlH7POs+8/g+hPtlZUNOtadtbUKdtb0lywpUoKEIL0SXRI710Kll02k"
        "xaSnLjj5z4z80dM79Fp3NtTR956RW0rXdMtNX02svzlre0Y1acvR4a7ryfdGvmv/AJO/g1rd1KtR0nUtITbapadqNSEIt+ilzY+X"
        "Y2ZBnxaY6RJEzWd6ztKEeHHsb8K+GWoUNQ0/bz1LU6ElKjeaxcSu50muzip+7FryajlE2pYRUHEzM93M2m072ncABw6gAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAFJFTpu6vgWtar/AEISl+COJnaN5Nt+jX/WpO41m8rf0q038syZ484ay8L9Z2uo5ylKXZvL+Jwp"
        "x58upjq8pZNPXnmvM+bbFK8tYjyhylPsmuvkh1k+jefRnGpJS6Z5Wv0iqk6ccJrLXVvudHdVyXN0eMPt6/E6qs8qSWXnyOxOM5p9"
        "Vjp27nXJNyz55y/QEd3U5Yk+Z5ffHfHwO6wrOjdUprooTi8emGmeZKLaTisvq2jlDOcprqm/ijmJ5ZiXrau9eWWy8GpQTXZrJyPD"
        "odx9L0axrZzz0ISz/wAKPcbipPNWLR4tQ2jlmYAAdnUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAC0btru223qVRd1QkvxWP4l3Oq4t6d1RnSqwjUpzi4yhJZTT8jzy1m9LV"
        "jvMO9LRW0WnwlrpP3YpJ5x6vuc4rMVhJ/AlTVOFGn3TcrOtOzf8AQfvx/X1X4mP3fCzVaHvUa1tcY7JycH+tGt8vB9Zin7m8en93"
        "bAxcV0uSPvbT6/3ZhPLytuWH8A4tSefdT7mSVOHuvUW39DVRv+jUjL+J0T2drsGk9MrSa9Ipr9pgzpNRXpOO30lnRq9Pbtkj6wsX"
        "SH6Ly+i+R1VH7mY4ivVmQR2Xrs28aXWj88I748PNer4X0CMMdnKpFfxEaPUW7Y7fSXP2zT16zkj6wxCK58vquuOp3Qin0y3js/XB"
        "m1rwp1etJeLUtbdfGbk/1IyLS+E1pbzjO+up3eOrpU14cH8/N/qM3FwjWZZ+5tHr0Yubi+kxx0tvPovuw6zrbT02T8qbj+EmjITq"
        "tralaUKdGjCNOlBKMYRWEkdpsfDSceOtJnfaIhrzLeMmS148ZmQAHs8gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAApjJUAUwhyoqAKcqGCoAoopFQAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAD/2Q=="
    ),
    "7_2.jpg": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAMCAgMCAgMDAwMEAwMEBQgFBQQEBQoHBwYIDAoMDAsKCwsNDhIQDQ4RDgsLEBYQERMU"
        "FRUVDA8XGBYUGBIUFRT/2wBDAQMEBAUEBQkFBQkUDQsNFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQU"
        "FBQUFBQUFBT/wAARCALQAtADASIAAhEBAxEB/8QAHgABAAAHAQEBAAAAAAAAAAAAAAEDBAUGBwgCCQr/xABQEAACAQMCBAIGBQUM"
        "CgEEAwEAAQIDBBEFBgcSITFBUQgTImFxgQkUkaHRMkKxwfAVGSM4UlNydZXD4fEWJDNDYoKSouLjYxcYNMJzg7K0/8QAGwEBAAID"
        "AQEAAAAAAAAAAAAAAAMFAgQGAQf/xAA8EQEAAgECAwUGBAQFAwUAAAAAAQIDBBEFEiETMUFRcWGBkaGx0QYUIsEHMkLhFRZSkvAj"
        "gvEzQ1Nicv/aAAwDAQACEQMRAD8A+qYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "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"
        "Ot2q9/W61b26qSdS4uZvxlUqOc3/AEseBqvRdWfHnjZqnEST9dtDazuNu7T8adzWzyajqMfNSnH6tTl/Jp1Gvyzoza1NW+2rqvj8"
        "r1kvko4/UUGTP+Y11cNe6m8z6/23b9adngm899vo+aH0Y/PU3/xPrSeU7Wi+nbrdVGfTbZV0qlhOg31pSyl7n/ifNr6LqavtxcS6"
        "yjiLoWiXvzVrM+im3biNlqcF1jCr7GPD3Fbp8k49ZF57p6Lnidea1qx7PozUAHYuXAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAEGc+cfKH7n74sb2NGcvrWnSjGcI59qnPt8cTX3nQhqz0hdPg9nW+qSXTTrqFScuVvFOXsy7de/K/kVXE8faaa23h1+Dd0d+TPX"
        "29Pi1ZtrUvrNmpypuE31cZdWvczJbCSlW7dX0Szn9PUwrSrrFRKkoypt/leLM00W7gq8FNZk32z2+053BfeIiZXOWu0zML5StG4c"
        "0qcWn5rP6T3TtakZdUvLv+plwivWLGMx8sYFalUioxSw349sFtGOIaE2U1Oi3JqKfL2z4Hqvm2UUk+ZrpFlfTSivBdejXRE2NnCU"
        "+drMvNroS9nvHRhzqHTbN1uatdSxGPVLoelN1580F/B5yn2yXCdBSXL4PwfiRVOMF7OEvcScm0bMebqtVeE0s5fL59iho27ubqfN"
        "TcoxWFLwXvMjhac3XGV3zj8Ckdm6NdyjhRb/AG7ENse7KMkKGjRlbdHDnWfys9fu8SsjSwspt5647tFU7Tng1y58O2X+JCcI0YqL"
        "lzSSw13/AEmUU5WPNuo3TzlZy/taJE7X1mFyvPn/AIMqXl4znr5v8T3DGMdE2vejyaxPeyidlB9XcZYbb69Eye1Cm4xcllvp5sny"
        "pywm17P7fI8RoqM1OUccr7nnLs933SZ2kKzzKKkv+JfiY9urQKWo2lSE8ypJcyWXFp+aZmtenH6rGpT7Po11WGWDW01YzlHK7Z5f"
        "LPuI82OJpMSyxXnm3hq6vtejpcPXuVSpHon0WMv3ry96JGn0vrG79pQtaUVXjqVNKtBYmlzRysrwxkzTUYR/cqVTz+0xnR9TpaNu"
        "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"
        "utSmv/jjJRpp/lVZwXVKRcNh7J0bhxszStr7etZWuk6Zbqhb02+eb7uU5v8AOnOTlOUn1lKTfifNDSuJ/F/b+79R3Tp+9qOp67qF"
        "ChaXN5rVhCvUq0KTk6dLLT5YJzk+WOMt5eX1Nu6X6dfHLa1OnG42/srXqePadKFW1m/g4zxn5Fdm4zo9beKzlitfb3/snt+GNfpY"
        "ma1i0+yXeFLStTuG/V2lXl8G1y5+0rIbP1CazmnSl4Nzz+g420X6UbVrCnTe5+D2pRj2lcaJqULhZ8cQnCP/APo2jtP6TXgnr9WF"
        "DVdQ1jaFxLo467pdSEU/6dPnil720WOn0ugzda5eb3qbUaXiOnna+GY+bo2jtmvCCUq8E/HCbPa2w85dwv8Ao/xLTsjjXsLiTRp1"
        "Nr7x0PXXU7U7G/p1KnzhnmXzRiXG/ihrG2Nb0Lbm3alKhq2p5qOrWgpcsc8sUs9Fl8zy0+xvajFpNJhnLeJmI/f3q7DTUajLGKvS"
        "fb07mf1NqScuaFys++Jqb0m9OvdH9H7iPcZUYw0C8XPTee9Nr4lrqa5xetZuo9b0+tDKSi40kvf/ALtfpMH4wbg4sb34f7i2hUtL"
        "G4oavZVLKrcUY03OEZrEuVKa64KHJrdDMfyXrPp/eVvh0WeL1ntKTG/n/aHFfos+mtpno6bN1nQNQ23ea5dX2pu+Va3vqdGEY+qh"
        "BRxJNt+w35dTeM/pSbH1UVb8PKzlUhlKtrME1n3KkXr0b9n67wC2je6RqHDrTd11K1/K8WoXunRlWipQhHkUvaeFyZ92Wb/suNmn"
        "6f7N7wxpWU4xTao0YRx8OakjCuo0N+s5OWfSVtnxTN5tGHn9vPH03cl3X0nmowfLS4Zwk2spz1iTT92FRLa/pJt63jc7DhbaTTWE"
        "3c3U3/200dtWfpP7Ht58tfQL+zmumaVrRml81JfoMp0b0luHmqQjGGtSsm+ijdWtSlj3Z5cG1jx8OydO2r9PrLRyTlx9fyk7esz9"
        "IcBWX0gfFa7u4KnwotoRb9n/AFW/nh/JFxq+m3x81CcadlwljP2unq9E1Gp0885PozpvEvaesNRtNyaZWm+qgruCk/k2mZJSnGtC"
        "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"
        "329zW1pwZ3LrFanChpU7WE20pXMlRSfwl1+4yin6KusVYQnea1Z0EpZlChSnV6fPlRtfRtZ0CV9Retb+ubiMVmstLt1zfBS5e/vy"
        "TdJ4j7V0e8uZ07e+1WDm4xnfXP5UU+nTnaT7eBa6X8NcLw7c1b5J9vSPlt9XLcR/iN+JdTvy5MOCPKsc0+/fmj5Q1TW9FjSqdzSt"
        "XuWtSrVc5lCyjhP/AKy0at6Juo2c3HTtw2t7Lq1G5t50envknJHRFtxQ2jc3UK09uVKFVdqtOfPGPv8AZknkyfSaG0uIlWVnY7ot"
        "Nu3vLzwWq1YxoTa/N55csoN58VJPHctrcG4NttkwWpHnvb7y5nF+MvxdNpvg1tMsx/TtSJn3ctZ+Evn1v3hjuXZNKp+6ul1IW6XS"
        "6otVaL/545S+eDXVKfLjLeD6Y794Kb80Czlcx0Wrr+iqHtahoNaF7Rx48yhmSWPOODkrfXCrR9aq1aun0f3H1DLTpxj/AAcnn86H"
        "5r+GPgU+p/DGOKzfhuWLx5Ttv8e747O54Z/ETPkyVw8f004b/wCqInb31neY9Ymfc0Qq3tJpp4faRmmkayqtrT5FyTh0zEs+s8PN"
        "wbfqYutPnOi3iFxQXracvmu3zwXfb20dVvJ0aNrp15dVJJYhb0JSlzfBI4HXaPJjns8tJi3ltL7TwrimDNTt8GWs0nxiY2+K8Utd"
        "rwzUVxWpyWMcs2n9xX0d6a3FctHVb+k085VzJpfFNmw9i+ilvPeN5b07iC0SjUxiFaPrbma/4aUe3/M0dA7Z4CcNuFU4R1+7o3Ws"
        "QSbVZRuay/5f9nTfuw37yfRfhTVa7ab05In/AFR1/wBvf9I9ql4z/Ejg/CN60v2148KTG2/tvvyx7t59jmHRtW39qDjVs6up6nKO"
        "ZKUbb1sV788rQ13eHES2px+sU9Qpcng7JdPe8R6HYk+Iuw4estIW17UjCPNCdSrhfZF9CgsdH2DuuXJpmufuLfTbSWoVXGnN/wBN"
        "pr/uR1FP4e6CI5s9p38+Su3w3l8wyfxm4hbJtptNTl8pyW3+O0R8nEceLW6Kdw838XJPDj6iGf0FLd8Tdy3Kmv3auY82fZgox6/J"
        "Hb3Er0NtxXGjLUrvb+na1bNL1dxaXVKlWl/RlKUebpns327HNOvejPqFG89Zb6drWk05fk0r60nUh3xhVFFZ+8pNR+DK47b6OceX"
        "02ifhP3d3w/+J+mzUiOKYcumn2xNq+61Y3n/AGxDWm19C3PxO3RpW3NMnd6xrWp3ELa1t5VZPnnJ922+kUstvskm/A+5fo18BtJ9"
        "HfhXpe1NO5K93FKvqN+o4d5dSS56n9HooxXhGKXmcEehVT2h6Omr6tr+49B1/XN21VK2srix07noWds0ubk5pKXrJvpJ46RSS7vP"
        "Y1P0urC9oQqaZsTeV/ObSVNac4v7sm5ouB6rTxvfHtPu6fNXcc/GfDNbMY9Pm3xx47W6z8N+joUHLu4PS+1Owtatb/Qy70RRw1PW"
        "PWQ+Ps8iNbal6YG+dz6lR0/QpQ+s3MuSlb6ZYc9WbfhHm5m/kdDi4HrMkc0xER5zMftu+dan8Y8L09uSJta3lFZ3+ezunm+w9HPn"
        "B7hdxCu9ZtNz783JqdKVGp62ho6unJtY6KsovkS6/kLPva7HQMfn8yq1OGmC/JS8W9sd393S8P1eXW4e2yYZx790W23285iO70eg"
        "AaqzAAAOI/pf/wCKDW/r6w/vDtw1P6UPo/ab6TfBjXNh6jeT0x3nq61rf04c7trinLmpz5crmWcpxysxk8NPDA/NeD6A3f0LXGan"
        "dVY2+59l16Ck1CpO7uoOUfBuP1d4+GWLT6FrjNUuqUbjc+y6NBySnUhd3U3GPi1H6us/DKA7L+iB/ig0P6+v/wC7O3DU/ovej/pv"
        "oy8GdD2Hp15PU5WfrK11qFSHI7m4qS5qk+XL5VnCUcvEYrLbyzbAAAAAAAAAAAACh120nf6Lf21OXJOtQqU4yXg3FpMriz7u1aGh"
        "7Z1K+nJR9TQk028e01iK+1owyTEUmZ7mVYmbREOfNnWjpacvXRUZxm17Pjnr1x8zNNGq8tR037SfbHcw/RqqqWVNJ9mpPPft4mT6"
        "TF3Nyqbbg5pr3rp8jkNPMRy8q/yxvvuyLHLLHfHmibFcsVJ9ZJ+H+J5pWrotReGvNPt8mVEkuRdenl4FzEK+ZVr5Z00vzvHo0Rpd"
        "lj7EU8JYimmsdlgmrtlrP3k0Ik5vw6N+/qG3jwa8n+B5j3ff9viT40vZ5uXp7yWHj1bey8ySx5tFbCSwu3Uo4ex4JLtlZIqt0k/z"
        "f5X+RNWdoRWjeVXzpe73J/geJqMstdH4tLBTVMuGYvMl8yEa0+XyeMYbPJt16kQVmnld5faUbk2++Pi8lRJuT69fi/2ZIr+xUUYv"
        "7yGySOilmn37/DB5opJ5xlZ74/ZnuTlOWOjx4JE28jGjCnFPMsZxjt9pBt4pI8lHcyTk5NJyXZYHLG2oqMujfV5eERpUfW1Yx5sJ"
        "e0+v4lDrFe4oVVFLNLH5UY+OfHH4Ec9N7SzrG/RR3WJVJPHLFrOe33mAapYPdG/NL299ZdlZ1synVXX2mnhNZ6t4aSaxl5Zmla4b"
        "TlFNt9E0Ypr+luVzG5zJVukozi+sJRfRprD8mVeo/XEeW/Vv4p2n2t/bW2zYbS0ahpunU3Tt6a7y6ynLxlJ+LZdyy7O1qW4Nt2N9"
        "UXLWqQxUX/Gm0/vWfmXo6nFy8leTu26KK/NzTzd4ACVgAAAAAAAAAAAAAAAAAAAAAAAAAADUHpBcQ7nh9p9jdSoV1plVzpV7iFNT"
        "p5aaUZPOYPOGnjD6rKeM/PLjTrFlTpVNTs41VSuG4SoySUXJrKlDq8Yz1+WD6rbm0Cx3FpFxZahbQu7WrFxqUZwUlNeMWn3TPnrx"
        "94MWW0dw1YaIqs9MuIyqRsbxKU6eH1SfjHyz1+J0fDI0+X/p3nlt5+E/ZwP4gya/R2/MYqdpj8u60ennHz9XFl5uOvThKndU1XSe"
        "VVxiX2+Jj9/uGlWllwSS6Ywby1bZ+g3VpJ17PlqKT9q2k4PHv648/AwzUOF2hXUHWpXN/aSTSUPYqJLzfRfpOq/IamkfotEx6uDx"
        "cb0Ga2+THNZ9Pt1+TC7TUYXlt7FOFOoorq2/vKW73DWtqkotRS8ORLBmMOGlrQlJR1OvFyX5UrVfqkeaPCayqS5qutxlHs4yt3GS"
        "/wC48/KauY22+cJI4hw+JmZnp6T9mBfX51akpOtPD6uLbeS/6LdXNxTcprlox6LPmZ1p3AKz1epSVLVa1PrjmhRi+/n1ZnlH0eLS"
        "1to0o63czcE8/wAFD7ceJnGiz0n9UfOGpn4vocldsduvpPT5NO6dcajXvYW9hTq1q8k3GNvFuTx1fRFbf61cwj9W1O3qUquPy3Fx"
        "l84vv8jb2i8ItX2RqVHVNu65S+tU84Vzb5Uk+8Zd1h/AyPWNzVLumob1201bqPLO/s6Ku7dLzcV7UDycWXHG/c1o1GmzWjliJn4S"
        "0rszeGvbQu6d/tvX7/R7mLzz2F3Om38Un29zRm2vcat075h6zdENM3FVh+TdXmnUVcr3+upxhPPxbMjseGPC/dtzG70rWrO3rz6c"
        "ttdyoTTx0ShP8Cn1bgNGhOX1PXHTSWF6+Km5PwfTApjraeeKxv5wzy6q+OvZxkmInwnfb94YHS3ZcVKv8HZ0KdfHLBqEkkse4ulv"
        "xc3bpto7WnVo0oYxGpCh7UcdMZef0F1ocD9XnOorfXrGrOHsvnpSj4eOM9kRseBeu3lSdLUvq+p1Mp0qcNRnRpdPGShS5n/1I2L5"
        "sm3XdoY9Nh5t4msR71hvOOG642D0i31aVtSrybq07dKVa5a8JTS5mv8AgWI+59yqsbDd9aj9a1iyttCsp0/4O71l/Vufxyl3fQzu"
        "lwY1bRdMxR17TtuUqvtToaPbRt5teUq9Vym/tMYuNN4d6BcSq6tWo6ndUXhyvdR+uvOOuIrovsNLm1EfyzyracegttGSs3mO7ptE"
        "J1jS2pTtW9Q4hWH12m1KlG0sHKnJeKlLmz9xQ1dEr7ilKjt7dOnatObeLelD1c0u+H3x0L7Dirw+treEbDSZyzHp9T0/kSS/4sIs"
        "L45bUcpK7sNQt/VvNNqlFTf/AHGE21Neva/FLGPRW6flfhE7/Of2SNV21v7Z9Gmpzu3aQi5wtad2q1HL/OVNtrPXvjJf9kcf+MXD"
        "e4nYaPSurCFRKf1dWbdKb5Uk1Tw1lpd0lnxLDrPGPauqWcs61rFOs3iMKlrzKC8kuvT3lp03ivRjeUqtvuG3qUacsRde2nTlD4ey"
        "0vka2TFOSN7xS3vWen1MYJ2xzlp7t4j4dG64enXxxoVVbVrbT6ckvalLRpqovf3x9xCpx14y7/qOM9X1+NGa6woThZU0v+XlbRrC"
        "54oajTpznaarp95BR9iNJc0nnvnKXT8SXQ4kXes0p046vGhViuWrTtaTjydfNYX3kOOIw/yYqx7t0+oyTqo2yajJMeUTt8erNIbK"
        "3TuHVacdSvEqtTrUlOs61ZRz15pz6R+PU7I9HHgzpm3Lajc0ru0ur2Ec1altVjWqqTz0qVc56J4UUkvNM4z2dtqhd1oVbq9qVU22"
        "1Sb5pZXZ5bWfxPoF6Mm09M29s519PtKNCd5y1K04ycqk2lhOcn0+S7fM0uJajNbHte3Ty8FpwDQ6Wmo5seKN/OZ3s3KlhIiAcq+m"
        "gAAAAAAAAAAAAAAAAAAAAAAABrT0htMnqnDS7hGVWEaVxRqzdJ4eFNd/NZa6Gyy2bl0mGu7f1HT5pONzQnS6+DcXh/J4NbU4+2w3"
        "x+cTCbDfs8lb+UuZ9G1Kmp1beMoylSjFd8t5S8H7mZ5tSLlGNR5xFNdc/rNW7W09K4hKUZc8YqDz28v1G6dv0Y22m8jj1cn1Tx5H"
        "I6CLXnefBf6rasbR4rms9G338CLks9Oj9/4+JKjNpYSx9xBzWenTPii93VSfTx3iv8SphLOVFfYUdGTy34ef+JcbJRnLOEl9pJTq"
        "xl6hDp4J/HBMjKcEljK8WunT4lTKnnmcfDxR4hHplpv3/wCKNrlmEW5hKOYvrjw8PsPCS5MZTfkuxN7+HT3sKgpySb6vu2/xM5jy"
        "Y7qOTSlFZjKL6Ybz/iOnVfc/8SNxbSjVims48/wZGdFxSWcp/Z9/QhnfdnCZSisdW/twSqj6vKXwKuhBcj/V0KCrOKcl2XnjGT23"
        "SIeRO8pKklV8enVlHXuZVK85Ta5EkorH4kq5rOlzJSwsZeCjUpV8Rp5i33w8dPkaVr+DYrXxXOhWbcpZ5Obwxj5Hi8t3cKT7tPPM"
        "v8CfaWjt6anUxKXh0/Aqn1S/J6d+pJFd46sZttO8MMvKU5yfVwkujXf/ABLVqdN1rarzvDisrLMk1GCqXVfEm8tLD6/cYnuytHT9"
        "GrVcPHModPFvw6/ArM0csTLfx9ZjZtnhRbSttjafz96nrKq+Epya+4y8tW1LZWe2dKo4UeS1pRaS8eVZLqdJhryYq18ohS5J5rzP"
        "tAATIwAAAAAAAAAAAAAAAAAAAAAAAAAAQfZnzf4973qahxH1arpULmVlGpVpequKKp1YzziUWs9s9vHGM92fSE1Zxb9HnbXFWnO5"
        "rQnpet4xHUrOK535esi+k18evvLHRZsWHJM5YnafkoOMaXU6rBEaWY3jwnx9/g+a+t7U16rZ2iqW7oycXUUvWRxhvOH+BZKnD/WY"
        "Wsp/XZzrS/JhTptpvy6dWdOb29H3fPD+U3UpVNV0mGZfXLFespqK7c8H7UPjjHvNa1N4aZoF4py+pfWWnH1qrym4Z7pRWVE7zT5Y"
        "vTfFbePV8W1uK2HJy6mnLPtjr8fFp3UuHvEJVKVWnZQu6eOtOLhzr4p4ZRWOna9d1IxnZUVVg3GUK2IPK+LOjbDd1pcWsK1GnK5W"
        "M80WnD7cmBa3p2mTu6t3Ctc07ipKdRUuWEsN9Wl17eXQmjJnrKGa6W9duke5g8bPVrOmqterp9tGKxyqUnJL5F/t9z6rpVriOoaX"
        "c0/CnUqNNfB/4kqts+vcUv8AVNH1fUXPq5U6FSpHL8MQiyottnanp7tpajtPUNLjXk6VKrdadWhGTSz0c4JZx1Jo1Nu61oj3tO2h"
        "x2jmx0mfSs/VCPEyq6dJfW6FPmx7GFjPlllYt6X016ylKlLHhyrDfv6li1PhLqFxXqXEHUo2858yjUt5R5Ph4YLDq/DvX7So61lU"
        "jVjFdVRquEn8U8E8arbvjdoW4bX+m8x6rpqmg6PvnVFR1G1sLK4uH0u1VVsoSx05pY5V18X82u5btc4G7v2TOlXuI65p9hJc1O6+"
        "r1J0JxS6OFxRcqcljxTME1K61rSLioqts4TX+8cpdPinlfoMt2lxm39sO3jU2puG60R/lTp29xJ0pN/yqb9h/NGjmvTJPNWsb+XW"
        "PnH2l0miwZMFeXJeZrPjExMR7p3+UwtT1vdOnXnLY6nVpwfszqyv2m8dsuRftP0jem5KUZ3G6vU05dIupqU5Zfu5P8CXebv3JxG1"
        "v92N0atpuqahVl/C16kYRqdO0VCGIxS8sYNxcLd3X3DnTq9azqbfVW4k5UZX9nTru3WfzVKWE/fgx5JinPyTM+XNH2Ml8fadnXLF"
        "dvHkmZ+G+2/vYftb0Y9Q3O6NdrXtyXmfVyoWVvKcMJ9W6ks9PflG4dM9C7WtG0ZX9fS7Hb9GD5qkr6pSc2ve3LC+cjAdzekVuzXK"
        "s5a1vmt6uDzSttMfqY0Wn0aUMrPk0jBN1cVa++KkKuo6tr+r1aL/ACry59YsY6flp/ckY1nPWd4ilI/3T+zG9dLkiee2TLPux1+E"
        "c0s43Fpmw9n3M46huGje1qefWRsqiqqK8l6tSWfmWaxnwh3VduhU1+vps5SXJU1C2qKm2/Bv1c1j7DRW793U3Wny6XQS5v8AeNyy"
        "/h0LNpu4abb9ZYUpYSlywqSgk/vJcmrnfl7T5f2T6fhkVp2kYfn/AHh1fqPoybI1mkp6RvjaUnKPhfwt6n/TPl/QYJrvo6aXpNw6"
        "S3loqw12uYyX2xyaftN4Qr15Uo2M6TT6ONxJrHXzRclf6hcTj6u1nFJLrUnzZz5dCGL4562tv/2p50+oxx+ik19b7/KZn6tg6jwX"
        "o6RTTst4bcqNx/nak5y+CUWYBqO36u29Zp2sbyheOs+ebt23l9MNp4x8/I83F/rtxSnD11dSlL2qVGXK0s+4yraGyVe1o/WasYOL"
        "9a6HNmo/Nf5mF60vG1Kz6vcd76aYtnyR18O/f9/g3x6OOwdQ35qNKlRsbpWSqpTvIRxGbw+ik+yz4/E+ie0NP0PZenWG27OvZ0Lq"
        "lRX+rRqRVWo0us+XPM/PJ877Lj9uS1lZ7Z2vcWui29aUbSnZ6HQf1mp4KHOszbb8FjuzsX0f+Ab2Ljce4G7nc1xB4jUn6z6rGS9p"
        "OT6yqNdG89Oy8W+a4jhmtObNfbyiOu/q7Xgetrlzdlo8U2j+q89IiPZ37+zub0ABzT6GAAAAAAAAAAAAAAAAAAAAAAAAEq6rRtra"
        "rVm8QpxcpN+CSyyaWzc9GdxtzVKVJN1J2tWMUu7bgzG07VmXsdZiHOuxbV1bWVxJPFSs2vf7TfgbCoXUaUeSKx8MfqMB2TdRnYW1"
        "JNy/g02136fAyijVal1l3fbv+ByelmK442X+aJm07r/Cu54w8+8i5pyWcfPqUFOrJ4UZYXljJNnOUkstPzwWEWas1XOlJSfv/QVU"
        "bn1HtJ9vHBYIXnqoNLLa8+33kJ6m2s9H17Luj3tIhhOPdltvfxrYUvk11f4lUlTkspxzjPvMNo6pHzz5eKz+kuFPVXH8qXJ48sn+"
        "Js0zxMdUVsUx3L+8OXteHh/me4ybws4Xgiw1NXm+qeI+Hf8AR2JU9Z9TDMm458M9/kSdrWGPZzLJHNY6vD+aJU5RjF4xFfo+wwi5"
        "3Nct89OC5U+7l1+4uWnaxG5hmS5Zrq15fYRRqa2naGU4bVjeWTQrQpwcoz7+SLXdKU5OUcP35KKrqME+ss48O/8AieP3SU/Zi1H3"
        "N9fv6nlssW6bva0mOrzcUuvM1zT8vD7UXPTLRU6XrJL25eT7FujVjHLfXPjjOPmRp6nJNx5s+9dSOs1id5ZzEzG0LlUqJVHj2klk"
        "t19qHOnTpS5W1193wyU9xfSqRwpey31+BTfWoQXtS5fBJ+JjbJv0h7Wm3e8SzRpyeW8eDZh++6Tr6Tbw5+Sl9YcpZX/C8dftMsrT"
        "VSHRvHmiwbmo+u0iqsLCw84XTHjkr8/Wkw28c7WiW9tGkp6TZyj2dCGP+lFaYtwy1L91Nj6VVcuacafqpPOesW1+oyk6fFaL462j"
        "xiFJkjlvMSAAlYAAAAAAAAAAAAAAAAAAAAAAAAAAAAACGE/A1rv/ANHfh7xHlOrrO2LSV3Pve2idvXz5ucMc3/Nk2WDOl7Y55qTt"
        "Psa+bT4dTTkzUi0eUxu5QvPQLsNH1L90Nm711LQrmOXCN9aUb2Cfk8qOV8U2WrVfRv8ASGtsw0Ti/pNCl4NadG1l/wBlGX6TsQG5"
        "Ouz2/nnf1iJVNeB6HHO+Gs0//Npj5b7OE770WPSm1K4jKpx0jRgu/qdRu4Z+UKUUVlL0MOOGraerTcHHW4v6HOqnqqquLiMZLs1z"
        "yXVZZ3ADH83kid4iPhCb/CsExy2m0/8AdP3cUL0LuLWlxUrDixp95OPalfaXKMH8Wm/0GIb34b8VtgWcrjdHD+03hptNP12o7VrO"
        "rVjFfnOjJKf2LB9BiEoqRsU4lnpPhPu2+jSzcA0mWNuse/f67vjfurX9h7gv6S0XUbqzrVItVrTVlCEqU02nHGV0+1mP/wCjsJtR"
        "tZ0bj1kXH+BqQaeO+eqPqPxp9ELhpx1dS617QoWetSXTWtKat7vP/FJLlqf86kcS8Svond46fc3Nxsvd+la5ayXs2+rU5Wdwvdzw"
        "U4Sfv9n4F1h4xWa8t/n93Kaj8LXreb4Z2j/6/afu1Lt/g3cVW7mrazjQlJNypNTeMeHdFfcaRtjT7n1V9G6Ul+TGpGUVj3ZSZ7sf"
        "QD9IPQ5zhHa9OtyyXJUtdZt+WS9zdRNfNGa6b6APG7X1R+v2em6blrL1DVo1HBf8nP8AcbtdfgjrvER6qPUcF1szyxF7T5zDB53W"
        "zKX+zoZmuy5JOP3y6l10n/Q/UqNad9eT0qhBJKNvaOrVq9OqjFSUfnKS+ZvTav0ZO4KtSM9wb9s7On40tNs5138p1JQX/abe2z9H"
        "Zw60e2jDUtU3BrdX851LyNvBv+jTimvtI8nFdNEdJnf2R93uH8McUtO8xER7Z+3Vxja2vCJXWbnbu5NSpp5dR3NtQcuv8lRlj7TN"
        "bPTvRx3DS9Te0N2bTnNcvrasKN1ST83yJvHyOx6PoN8GKVu6b2lOrKUcOrU1O7c38/WGNbg+jv4V6vRlGzet6PP82VvqLqpfKqpG"
        "lPE9PfxtC4p+HeJ4f/jtHlMT9en1cpVvRO4UapVjX2/x629Qoy6+p1SxVKcevl62GPsK++4T8Edg2iqbj402d/OMelrt3T/XTnjy"
        "eZ4+eDYG6/ovLuU3U25xBjH/AOPVNOefd7dOf/6mGVvoweJF7JxuN47a9XhxU0rmTSfjyumuvzPK6rH3xnn4R9mxfh2qtMRk0kf7"
        "rbfDmax1nifwr25VqvaW0dU3PVz/AAd3uq5VKkn5qhR6v/mkvgVO1Ne4pce7/wD0W2nZwtKEmvW2WgWtOws6VN95XE4JNx99STb8"
        "E+x0hw3+i52/pEqNXem77/cUYYzZadSVlRl7pTblNr4OJ2Fsbh5tzhroVHRtsaNZ6JptLqqFpT5VJ/ypPvOX/FJt+8jzcTxxXan6"
        "p85/59kmm/DmbJbfLMY6+Ve+Y8v/ADu1L6N3om6FwOt46rezp65vCrDFXUpwxTtk11hbxf5K8HN+1L3Lob8wiIOey5b5rTfJO8u9"
        "02lw6PFGHBXasAAIm0AAAAAAAAAAAAAAAAAAAAAAAAGEcZd31NlbA1C/t3JXdTFvQlGOXGc+mfksv5Gbln3TtXT946VLTtTpSq2z"
        "kppQm4tSXZpr4mvqK3vhtXFO1pjolxTWt6zeN43ceaJvJ6Ra0LqFarJQTy5UspeDWfAzrSt72WsQ9bQr+t5cJpNS7+43NpPBTaOl"
        "QgnpNO/lD8md+/XNfJ9PHyL7c7E29dW31epotgqXgqdvGGPg4pNHOYOGarHXa14+a5y67BeelZ+TScNarVP95yJrovFfb+pldR1W"
        "rFP+G5l5N5Mw1PgXpdao6mm395ps85VNyVWl9kuv3mNXXB/dNOtKFG9sK1OT6VlzRcfjBr9DMrYNTj767+nVhGXDf+rb1Wuvqcqs"
        "mudvPk8Y+R6p3MpwWJN+KMi0zgLc0qbqXW5rn6zLuqEPYX2v8CTqfCzc+mRg7DULfWIdp068fVy+WW0/tHYaiI5rUn5S97XDM7RZ"
        "Zqd2+Z8zzL7G/tPFxuChY5VXo/fP7ypXC/eV/Ta+r6Vp3h7VxOTfyjlEKPArc8q8ala/0aazlr1dT9GMMh5NTMbUxyki+H+q0Fju"
        "ahUi1Brlffkmmisp3H7oRcoJ4Xi+iX2Fwp8E7+mo1P3Rsp1se0vqzjFP3NP9RR3vD3eFlOMbejYX1NfnQuXSa+TiS8mprH66T7uv"
        "0R8+GZ/TaFs1G9oWVShRq1eWdaSjFPr36Z6E2TubZterm5Lp06l/0vhBe6poGsw126o0dTvvVq2nb/wqs4walHDaWW5dWSK3Cbd8"
        "ui3Jp1RJdHUsZJ/PEjycGo25uSevp09d5exlw93NHzWii7irJOc3JPwk/wBRNqTq0V7MnldMZ/Uy82XCHcPIvrO6KFOWcv6vY5++"
        "Uyo/+idzVk5V913zb8KNtSgl9qZJGm1Ex/JPxj7sZzYt/wCb5T9mKy1utR9molNLxl0+RVUNXhXVPly+n5LecGTVuCyq0eV7ivpS"
        "8JVKNJr7OVFDX4LarTpr6puO35uvStpqx7vyZo8/L6uv9G/vj7na4Lf1bfH7LfG5pybTly+9voSJ45nmTx9hOXCfd9vLmjeaNctd"
        "utWi390ir/8ApjujUYwo3N3YWFOXSpWt6k51Ixffk9mKzjxZj2eonvxzuc+KO60KKnc0ZYhCVNzb/JjJZ+xFs1y+sp6Zc0KdzTld"
        "OLi6cWnJN/Aym/8AR60mtdU6lnqN1Y0kvaglGcnLGOZTeGn9pRXHAGtYyjPTNblUS70r2msf9UfwPbabV7TE06esPa5sG8TzfJd+"
        "BF3J6BqFlLvb3POvhOKf6UzZpifD3Z9baOn3MLmtTrXFxUU5eqy4pJYSy+r8TLC+0lLUwVrbvhVZ7RbLa1e4ABtoAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAg+pEAQwOVEQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACGCIAEMEQBDBEA"
        "AQx0IgCCWCIAAAAAAAIYIgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP/Z"
    ),
}

if __name__ == "__main__":
    TebakGambarLautan().run()
