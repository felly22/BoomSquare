"""
BoomSquare - Complete Responsive Pygame GUI
Jalankan langsung: python boomsquare.py
"""

import importlib
import io
import math
import os
import random
import struct
import sys
import wave

try:
    import pygame
except ImportError:
    print("Pygame belum terpasang! Jalankan perintah berikut di terminal:")
    print("    python -m pip install pygame")
    print("atau untuk Python 3.13/3.14:")
    print("    python -m pip install pygame-ce")
    input("\nTekan Enter untuk keluar...")
    sys.exit(1)


# ============================================================================
# 1) KONSTANTA & TEMA BOOMSQUARE
# ============================================================================
TITLE = "BoomSquare"
FPS = 60

UKURAN_KOTAK = 60
JUMLAH = 8

LEBAR_PAPAN = UKURAN_KOTAK * JUMLAH             # 480
TINGGI_AREA_BALOK = 195
TINGGI_LAYAR = LEBAR_PAPAN + TINGGI_AREA_BALOK  # 675
LEBAR_SLOT = LEBAR_PAPAN // 3                   # 160

# Warna dasar
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (180, 180, 180)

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

# Warna yang digunakan saat game pertama kali dijalankan
WARNA_BG = THEMES[DEFAULT_THEME]["background"]
WARNA_KOSONG = THEMES[DEFAULT_THEME]["empty"]
WARNA_ISI = THEMES[DEFAULT_THEME]["block"]
WARNA_TEKS = THEMES[DEFAULT_THEME]["text"]

# Aturan map: tiap 2 level berganti map (Total 10 Level)
THEME_ORDER = ["Candy", "Ocean", "Forest", "Lava", "Galaxy"]
LEVELS_PER_MAP = 2
TOTAL_LEVELS = len(THEME_ORDER) * LEVELS_PER_MAP


def get_theme_for_level(level: int) -> str:
    idx = max(0, min(len(THEME_ORDER) - 1, (level - 1) // LEVELS_PER_MAP))
    return THEME_ORDER[idx]


def clamp_rgb(r, g, b):
    return (max(0, min(255, int(r))), max(0, min(255, int(g))), max(0, min(255, int(b))))


def tint(color, delta):
    return clamp_rgb(color[0] + delta, color[1] + delta, color[2] + delta)


def is_dark(color):
    return (color[0] * 0.299 + color[1] * 0.587 + color[2] * 0.114) < 128


def make_font(size: int, bold: bool = True):
    for name in ("segoeui", "arial", "dejavusans", "helvetica"):
        try:
            f = pygame.font.SysFont(name, size, bold=bold)
            if f:
                return f
        except Exception:
            pass
    return pygame.font.Font(None, size + 4)


def draw_rect_safe(surf, color, rect, width=0, border_radius=0):
    """Kompatibel dengan Pygame 1.9 dan Pygame 2.x / pygame-ce."""
    try:
        pygame.draw.rect(surf, color, rect, width=width, border_radius=border_radius)
    except TypeError:
        pygame.draw.rect(surf, color, rect, width)


# ============================================================================
# 2) SOUND MANAGER (CEPAT & ANTI-CRASH JIKA AUDIO/FOLDER BERMASALAH)
# ============================================================================
SOUND_DIR = os.path.join("assets", "sounds")
EXTENSIONS = (".ogg", ".mp3", ".wav")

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


def _seq(notes, dur, vol=0.45, shape="sine", decay=2.0):
    out = []
    for f in notes:
        out.extend(_tone(f, f, dur, vol, shape, decay))
    return out


def _write(path, samples):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(_RATE)
        w.writeframes(
            b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)) for s in samples)
        )


def _music_loop(melody_notes, bass_notes, step, shape, seed):
    rnd = random.Random(seed)
    mel, bass = [], []
    for i in range(16):
        f = rnd.choice(melody_notes)
        mel.extend(_tone(f, f, step, 0.30, shape, 2.5))
        b = bass_notes[(i // 4) % len(bass_notes)]
        bass.extend(_tone(b, b, step, 0.25, "sine", 1.5))
    return [a + b for a, b in zip(mel, bass)]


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


def resource_path(rel):
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, rel)


class SoundManager:
    def __init__(self, music_volume=0.4, sfx_volume=1.0):
        self.music_volume = music_volume
        self.sfx_volume = sfx_volume
        self.muted = False
        self.current_music = None
        self.sfx = {}
        self.music_paths = {}
        self.audio_ready = False

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(44100, -16, 2, 512)
            pygame.mixer.set_num_channels(16)
            self.audio_ready = True
        except Exception as e:
            print(f"[Audio] Berjalan dalam mode senyap ({e})")
            return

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
            for n in MUSIC_NAMES:
                path = self._find_or_create(n)
                if path and os.path.exists(path) and os.path.getsize(path) > 44:
                    self.music_paths[n] = path
            pygame.mixer.music.set_volume(self.music_volume)
        except Exception as e:
            print(f"[Audio] Sebagian file audio dilewati ({e})")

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

    def play_sfx(self, name):
        if not self.audio_ready or self.muted or name not in self.sfx:
            return
        try:
            ch = self.sfx[name].play()
            if ch:
                ch.set_volume(self.sfx_volume)
        except Exception:
            pass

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

    def stop_music(self, fade_ms=400):
        if not self.audio_ready:
            return
        try:
            pygame.mixer.music.fadeout(fade_ms)
            self.current_music = None
        except Exception:
            pass

    def pause_music(self):
        if self.audio_ready:
            try:
                pygame.mixer.music.pause()
            except Exception:
                pass

    def resume_music(self):
        if self.audio_ready:
            try:
                pygame.mixer.music.unpause()
            except Exception:
                pass

    def set_music_volume(self, v):
        self.music_volume = max(0.0, min(1.0, v))
        if self.audio_ready and not self.muted:
            try:
                pygame.mixer.music.set_volume(self.music_volume)
            except Exception:
                pass

    def set_sfx_volume(self, v):
        self.sfx_volume = max(0.0, min(1.0, v))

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

    def win(self):
        self.stop_music(250)
        self.play_sfx("win")

    def game_over(self):
        self.stop_music(250)
        self.play_sfx("gameover")


# ============================================================================
# 3) LAZY IMPORT MINIGAME EKSTERNAL + MINIGAME BAWAAN RESPONSIF
#    Jika nanti kamu membuat file `minigame.py` di folder yang sama berisi:
#        def run_minigame(screen, clock, sound, theme, level):
#            return {"won": True, "bonus": 150}
#    file ini akan otomatis memanggilnya saat tombol Minigame ditekan.
# ============================================================================
def _builtin_minigame(window, clock, sound, theme, level):
    font_big = make_font(32, True)
    font_sm = make_font(18, True)

    a = random.randint(2, 5 + level * 2)
    b = random.randint(2, 5 + level * 2)
    jawaban = a + b
    pilihan = [jawaban, jawaban + random.randint(1, 4), max(1, jawaban - random.randint(1, 3))]
    random.shuffle(pilihan)

    sisa_waktu = 8.0
    while sisa_waktu > 0:
        dt = min(0.05, clock.tick(FPS) / 1000.0)
        sisa_waktu -= dt
        window = pygame.display.get_surface() or window
        w, h = window.get_size()
        btn_w = min(260, int(w * 0.62))
        btn_h = 54
        start_y = int(h * 0.44)
        tombol_rects = [
            pygame.Rect(w // 2 - btn_w // 2, start_y + i * 70, btn_w, btn_h)
            for i in range(3)
        ]
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return {"won": False, "bonus": 0, "quit": True}
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return {"won": False, "bonus": 0}
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, rect in enumerate(tombol_rects):
                    if rect.collidepoint(event.pos):
                        sound.button_click()
                        if pilihan[i] == jawaban:
                            return {"won": True, "bonus": 100 * level}
                        return {"won": False, "bonus": 0}

        window.fill(theme["background"])
        t_judul = font_big.render(f"MINIGAME LV.{level}", True, theme["text"])
        t_waktu = font_sm.render(f"Sisa Waktu: {sisa_waktu:.1f} dtk  (ESC: Batal)", True, theme["text"])
        t_soal = font_big.render(f"{a} + {b} = ?", True, theme["block"])
        window.blit(t_judul, t_judul.get_rect(center=(w // 2, int(h * 0.16))))
        window.blit(t_waktu, t_waktu.get_rect(center=(w // 2, int(h * 0.24))))
        window.blit(t_soal, t_soal.get_rect(center=(w // 2, int(h * 0.34))))

        for i, rect in enumerate(tombol_rects):
            col = tint(theme["block_2"], 22) if rect.collidepoint(mouse_pos) else theme["block_2"]
            draw_rect_safe(window, tint(col, -45), rect.move(0, 4), border_radius=14)
            draw_rect_safe(window, col, rect, border_radius=14)
            txt = font_sm.render(str(pilihan[i]), True, WHITE)
            window.blit(txt, txt.get_rect(center=rect.center))

        pygame.display.flip()

    return {"won": False, "bonus": 0}


def launch_minigame(window, clock, sound, theme, level):
    try:
        mod = importlib.import_module("minigame")
        fn = getattr(mod, "run_minigame", None)
        if callable(fn):
            return fn(window, clock, sound, theme, level)
    except Exception:
        pass
    return _builtin_minigame(window, clock, sound, theme, level)


# ============================================================================
# 4) SFX MAKHLUK INTERAKTIF (TERIAK MONYET, API IBLIS, AURA GOLEM)
# ============================================================================
class ExtraCreatureSFX:
    def __init__(self, sound_manager: SoundManager):
        self.sm = sound_manager
        self.sounds = {}
        if not sound_manager.audio_ready:
            return
        try:
            self.sounds["pop"] = self._build_wav(self._synth_pop())
            self.sounds["splash"] = self._build_wav(self._synth_splash())
            self.sounds["monkey"] = self._build_wav(self._synth_monkey())
            self.sounds["demon"] = self._build_wav(self._synth_demon())
            self.sounds["golem"] = self._build_wav(self._synth_golem())
        except Exception:
            self.sounds = {}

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

    def _synth_pop(self, rate=11025):
        n = int(rate * 0.09)
        phase, out = 0.0, []
        for i in range(n):
            t = i / n
            phase += 2 * math.pi * (450 + 650 * t) / rate
            out.append(math.sin(phase) * math.exp(-6 * t) * 0.5)
        return out

    def _synth_splash(self, rate=11025):
        rnd = random.Random(11)
        n = int(rate * 0.22)
        return [
            (math.sin(2 * math.pi * (300 + 500 * (i / n)) * (i / n)) * 0.35 + rnd.uniform(-1, 1) * 0.25)
            * math.exp(-4.5 * (i / n))
            for i in range(n)
        ]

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


# ============================================================================
# 5) KOMPONEN UI RESPONSIF (HOVER SPRING, IKON PAUSE, SLIDER)
# ============================================================================
class UIButton:
    def __init__(self, rect, text="", bg=(255, 105, 150), fg=WHITE, radius=16, icon=None, font_size=22):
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

    def update(self, mouse_pos, dt):
        self.hover = self.rect.collidepoint(mouse_pos)
        target = 1.0 if self.hover else 0.0
        self.anim += (target - self.anim) * min(1.0, 18.0 * dt)

    def handle_event(self, event, pos):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(pos):
                self.pressed = True
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.pressed = False
        return False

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


class UISlider:
    def __init__(self, x, y, w, value=0.5, accent=(255, 105, 150)):
        self.rect = pygame.Rect(x, y, w, 12)
        self.value = max(0.0, min(1.0, value))
        self.accent = accent
        self.dragging = False

    def is_hovered(self, pos):
        return self.rect.inflate(18, 26).collidepoint(pos)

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

    def _set_from_x(self, mx):
        self.value = max(0.0, min(1.0, (mx - self.rect.x) / self.rect.w))

    def draw(self, surf):
        draw_rect_safe(surf, (130, 130, 145), self.rect, border_radius=6)
        fill_w = int(self.rect.w * self.value)
        if fill_w > 0:
            draw_rect_safe(surf, self.accent, (self.rect.x, self.rect.y, fill_w, self.rect.h), border_radius=6)
        kx, ky = self.rect.x + fill_w, self.rect.centery
        pygame.draw.circle(surf, WHITE, (kx, ky), 12 if self.dragging else 10)
        pygame.draw.circle(surf, self.accent, (kx, ky), 7)


# ============================================================================
# 6) DUNIA INTERAKTIF PER MAP
#    - Candy  : Permen meletus saat diklik
#    - Ocean  : Ikan menjauh saat kursor mendekat / klik
#    - Forest : Monyet teriak saat KEPALANYA ditekan
#    - Lava   : Iblis teriak + menyembur api saat ditekan
#    - Galaxy : Golem kosmik mengeluarkan aura + rune saat ditekan
# ============================================================================
class InteractiveWorld:
    def __init__(self, theme_name: str, extra_sfx: ExtraCreatureSFX, mode: str = "full"):
        self.theme_name = theme_name
        self.theme = THEMES[theme_name]
        self.sfx = extra_sfx
        self.mode = mode  # "full" (Home) atau "habitat" (Play Screen)
        self.t = 0.0
        self.particles = []
        self.waves = []
        self.bubbles = []
        self.shout_timer = 0.0
        self.shout_text = ""
        self.font_shout = make_font(18, True)
        self._init_entities()

    def _init_entities(self):
        self.candies, self.fishes, self.stars = [], [], []
        y_min = 66 if self.mode == "habitat" else 40
        y_max = 130 if self.mode == "habitat" else TINGGI_LAYAR - 95

        if self.theme_name == "Candy":
            colors = [self.theme["block"], self.theme["block_2"], self.theme["block_3"]]
            for _ in range(7 if self.mode == "habitat" else 14):
                self.candies.append({
                    "x": random.uniform(30, LEBAR_PAPAN - 30),
                    "y": random.uniform(y_min, y_max),
                    "r": random.randint(12, 20),
                    "color": random.choice(colors),
                    "phase": random.uniform(0, 6.28),
                    "pop": 0.0,
                })
        elif self.theme_name == "Ocean":
            colors = [(255, 145, 90), (255, 215, 80), (65, 150, 220), (70, 205, 190), (255, 110, 155)]
            for _ in range(7 if self.mode == "habitat" else 10):
                self.fishes.append({
                    "x": random.uniform(40, LEBAR_PAPAN - 40),
                    "y": random.uniform(y_min + 8, y_max - 8),
                    "vx": random.choice([-1, 1]) * random.uniform(35, 70),
                    "vy": random.uniform(-12, 12),
                    "size": random.randint(12, 17) if self.mode == "habitat" else random.randint(14, 22),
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

    def _creature_anchor(self):
        return (LEBAR_PAPAN // 2, 100, 0.78) if self.mode == "habitat" else (392, 165, 1.0)

    def _get_monkey_head(self):
        cx, cy, sc = self._creature_anchor()
        sway = math.sin(self.t * 2.1) * (10 * sc)
        shake = math.sin(self.t * 48) * 4 if self.shout_timer > 0 else 0
        return cx + sway + shake, cy - 6 * sc, 20 * sc

    def is_hovering_interactive(self, pos):
        mx, my = pos
        if self.theme_name == "Candy":
            for c in self.candies:
                cy = c["y"] + math.sin(self.t * 2.2 + c["phase"]) * 6
                if math.hypot(mx - c["x"], my - cy) <= c["r"] + 8:
                    return True
        elif self.theme_name == "Forest":
            hx, hy, hr = self._get_monkey_head()
            return math.hypot(mx - hx, my - hy) <= hr + 10
        elif self.theme_name in ("Lava", "Galaxy"):
            cx, cy, sc = self._creature_anchor()
            return math.hypot(mx - cx, my - cy) <= 48 * sc
        return False

    def handle_click(self, pos):
        mx, my = pos
        if self.theme_name == "Candy":
            for c in self.candies:
                cy = c["y"] + math.sin(self.t * 2.2 + c["phase"]) * 6
                if math.hypot(mx - c["x"], my - cy) <= c["r"] + 8:
                    c["pop"] = 0.25
                    self.sfx.play("pop")
                    for _ in range(10):
                        ang = random.uniform(0, 6.28)
                        spd = random.uniform(50, 130)
                        self.particles.append({
                            "x": c["x"], "y": cy,
                            "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                            "life": 0.45, "max_life": 0.45, "r": 4, "color": c["color"],
                        })
                    return True

        elif self.theme_name == "Ocean":
            if self.mode == "full" or (55 <= my <= 145):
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
                self.shout_text = "UAA-AA-AA!!"
                self.sfx.play("monkey")
                for i in range(3):
                    self.waves.append({
                        "x": hx, "y": hy, "r": hr + i * 8, "max_r": 95 + i * 18,
                        "color": (255, 245, 140), "life": 0.65,
                    })
                return True

        elif self.theme_name == "Lava":
            cx, cy, sc = self._creature_anchor()
            if math.hypot(mx - cx, my - cy) <= 48 * sc:
                self.shout_timer = 1.35
                self.shout_text = "GRAAAHHH!!"
                self.sfx.play("demon")
                self.waves.append({"x": cx, "y": cy, "r": 16, "max_r": 95, "color": (255, 140, 40), "life": 0.5})
                return True

        elif self.theme_name == "Galaxy":
            cx, cy, sc = self._creature_anchor()
            if math.hypot(mx - cx, my - cy) <= 50 * sc:
                self.shout_timer = 1.6
                self.shout_text = "COSMIC AURA!"
                self.sfx.play("golem")
                for i, col in enumerate([(180, 80, 255), (65, 195, 255), (240, 140, 255)]):
                    self.waves.append({
                        "x": cx, "y": cy, "r": 14 + i * 10, "max_r": 145 + i * 25,
                        "color": col, "life": 0.95,
                    })
                for _ in range(26):
                    ang = random.uniform(0, 6.28)
                    spd = random.uniform(60, 190)
                    self.particles.append({
                        "x": cx, "y": cy,
                        "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                        "life": 0.9, "max_life": 0.9, "r": random.randint(2, 5),
                        "color": random.choice([(180, 80, 255), (85, 210, 255), (255, 235, 255)]),
                    })
                return True
        return False

    def update(self, dt, mouse_pos):
        self.t += dt
        if self.shout_timer > 0:
            self.shout_timer = max(0.0, self.shout_timer - dt)

        y_min = 66 if self.mode == "habitat" else 35
        y_max = 130 if self.mode == "habitat" else TINGGI_LAYAR - 95

        for c in self.candies:
            if c["pop"] > 0:
                c["pop"] = max(0.0, c["pop"] - dt)

        if self.theme_name == "Ocean":
            mx, my = mouse_pos
            flee_radius = 115 if self.mode == "habitat" else 135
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

        if self.theme_name == "Lava" and self.shout_timer > 0.15:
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

        for b in self.bubbles[:]:
            b["life"] -= dt
            b["y"] += b["vy"] * dt
            if b["life"] <= 0:
                self.bubbles.remove(b)

        for w in self.waves[:]:
            w["life"] -= dt
            w["r"] += (w["max_r"] - w["r"]) * min(1.0, 6.5 * dt)
            if w["life"] <= 0:
                self.waves.remove(w)

    def draw(self, surf):
        surf.fill(self.theme["background"])
        if self.mode == "habitat":
            habitat_rect = pygame.Rect(14, 58, LEBAR_PAPAN - 28, 80)
            panel_col = tint(self.theme["empty"], -10 if is_dark(self.theme["background"]) else 8)
            draw_rect_safe(surf, panel_col, habitat_rect, border_radius=16)
            draw_rect_safe(surf, self.theme["obstacle"], habitat_rect, width=2, border_radius=16)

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

        for w in self.waves:
            alpha = int(max(0, min(255, w["life"] * 255)))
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

        if self.shout_timer > 0 and self.shout_text:
            cx, cy, sc = self._creature_anchor()
            bx = int(cx + 68) if self.mode == "habitat" else int(cx - 58 * sc)
            by = int(cy - 18) if self.mode == "habitat" else int(cy - 44 * sc)
            txt = self.font_shout.render(self.shout_text, True, BLACK)
            box = txt.get_rect(center=(bx, by)).inflate(16, 10)
            draw_rect_safe(surf, WHITE, box, border_radius=10)
            draw_rect_safe(surf, self.theme["block"], box, width=2, border_radius=10)
            surf.blit(txt, txt.get_rect(center=box.center))

    def _draw_candy(self, surf):
        for c in self.candies:
            cy = c["y"] + math.sin(self.t * 2.2 + c["phase"]) * 6
            r = int(c["r"] * (1.35 if c["pop"] > 0 else 1.0))
            pygame.draw.circle(surf, c["color"], (int(c["x"]), int(cy)), r)
            pygame.draw.circle(surf, WHITE, (int(c["x"] - r * 0.3), int(cy - r * 0.3)), max(2, r // 4))
            pygame.draw.arc(
                surf, WHITE,
                pygame.Rect(int(c["x"] - r * 0.65), int(cy - r * 0.65), int(r * 1.3), int(r * 1.3)),
                0.4, 2.2, 2,
            )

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

    def _draw_forest(self, surf):
        cx, cy, sc = self._creature_anchor()
        hx, hy, hr = self._get_monkey_head()
        top_y = 58 if self.mode == "habitat" else 0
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

    def _draw_lava(self, surf):
        cx, cy, sc = self._creature_anchor()
        bob = math.sin(self.t * 3.0) * (5 * sc)
        shake = math.sin(self.t * 50) * 3 if self.shout_timer > 0 else 0
        dx, dy = int(cx + shake), int(cy + bob)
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

    def _draw_galaxy(self, surf):
        for st in self.stars:
            if self.mode == "habitat" and not (58 <= st["y"] <= 138):
                continue
            glow = 160 + int(95 * math.sin(self.t * 3 + st["phase"]))
            pygame.draw.circle(surf, (glow, glow, 255), (int(st["x"]), int(st["y"])), max(1, int(st["r"])))

        cx, cy, sc = self._creature_anchor()
        gx, gy = int(cx), int(cy + math.sin(self.t * 2.5) * (6 * sc))

        aura_r = int((34 + (16 if self.shout_timer > 0 else 4) + 5 * math.sin(self.t * 8)) * sc)
        aura_s = pygame.Surface((aura_r * 2 + 4, aura_r * 2 + 4), pygame.SRCALPHA)
        alpha = 145 if self.shout_timer > 0 else 65
        pygame.draw.circle(aura_s, (170, 90, 255, alpha), (aura_r + 2, aura_r + 2), aura_r)
        pygame.draw.circle(aura_s, (80, 210, 255, alpha), (aura_r + 2, aura_r + 2), int(aura_r * 0.72), 3)
        surf.blit(aura_s, (gx - aura_r - 2, gy - aura_r - 2))

        if self.shout_timer > 0:
            for i in range(6):
                ang = self.t * 3.8 + i * (math.pi / 3)
                pygame.draw.circle(
                    surf, (110, 230, 255),
                    (int(gx + math.cos(ang) * 42 * sc), int(gy + math.sin(ang) * 42 * sc)),
                    max(2, int(4 * sc)),
                )

        fist_y = gy + int(math.sin(self.t * 4) * 5 * sc)
        draw_rect_safe(surf, (95, 80, 145), pygame.Rect(int(gx - 42 * sc), int(fist_y - 8 * sc), int(14 * sc), int(16 * sc)), border_radius=4)
        draw_rect_safe(surf, (95, 80, 145), pygame.Rect(int(gx + 28 * sc), int(fist_y - 8 * sc), int(14 * sc), int(16 * sc)), border_radius=4)

        pts = [
            (gx, int(gy - 28 * sc)),
            (int(gx + 22 * sc), int(gy - 8 * sc)),
            (int(gx + 16 * sc), int(gy + 24 * sc)),
            (int(gx - 16 * sc), int(gy + 24 * sc)),
            (int(gx - 22 * sc), int(gy - 8 * sc)),
        ]
        pygame.draw.polygon(surf, (85, 65, 130), pts)
        pygame.draw.polygon(surf, (185, 120, 255), pts, 2)

        core = WHITE if self.shout_timer > 0 else (90, 220, 255)
        pygame.draw.polygon(
            surf, core,
            [
                (gx, int(gy - 4 * sc)),
                (int(gx + 7 * sc), int(gy + 6 * sc)),
                (gx, int(gy + 16 * sc)),
                (int(gx - 7 * sc), int(gy + 6 * sc)),
            ],
        )
        draw_rect_safe(surf, core, pygame.Rect(int(gx - 10 * sc), int(gy - 14 * sc), int(20 * sc), max(3, int(5 * sc))), border_radius=2)


# ============================================================================
# 7) APLIKASI UTAMA GUI BOOMSQUARE (RESIZABLE & SUPER RESPONSIF)
# ============================================================================
class BoomSquareGUI:
    def __init__(self):
        pygame.init()
        pygame.font.init()

        init_w, init_h = self._compute_initial_window_size()
        self.fullscreen = False
        self.windowed_size = (init_w, init_h)
        self.window = pygame.display.set_mode((init_w, init_h), pygame.RESIZABLE)
        pygame.display.set_caption(f"{TITLE}  (F11: Fullscreen)")

        # Gunakan depth=32 agar smoothscale selalu aman di semua monitor
        self.canvas = pygame.Surface((LEBAR_PAPAN, TINGGI_LAYAR), 0, 32)
        self.clock = pygame.time.Clock()
        self.running = True
        self._cursor_hand = False
        self.click_ripples = []

        # Tampilkan layar secepat mungkin sebelum init audio
        self._show_loading_frame()

        self.sound = SoundManager()
        self.extra_sfx = ExtraCreatureSFX(self.sound)
        self.sound.background_music()

        self.font_title = make_font(48, True)
        self.font_h1 = make_font(28, True)
        self.font_h2 = make_font(18, True)
        self.font_sm = make_font(14, True)
        self.font_xs = make_font(12, False)

        self.state = "HOME"   # "HOME", "LEVEL_SELECT", "PLAY"
        self.overlay = None   # None, "SETTINGS", "PAUSE", "LEVEL_CLEAR"
        self.current_level = 1
        self.max_unlocked_level = 1
        self.completed_maps = set()
        self.unlocked_bgs = {DEFAULT_THEME}
        self.home_bg_theme = DEFAULT_THEME
        self.play_bg_override = None

        self.score = 0
        self.toast_text = ""
        self.toast_timer = 0.0
        self.board = [[0 for _ in range(JUMLAH)] for _ in range(JUMLAH)]

        self.home_world = InteractiveWorld(self.home_bg_theme, self.extra_sfx, mode="full")
        self.play_world = InteractiveWorld(self._active_play_theme(), self.extra_sfx, mode="habitat")
        self._build_ui()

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

    def _show_loading_frame(self):
        self.window.fill(WARNA_BG)
        f = make_font(32, True)
        t = f.render(f"Memuat {TITLE}...", True, WARNA_TEKS)
        self.window.blit(t, t.get_rect(center=self.window.get_rect().center))
        pygame.display.flip()
        pygame.event.pump()

    def _viewport(self):
        self.window = pygame.display.get_surface() or self.window
        win_w, win_h = self.window.get_size()
        scale = max(0.2, min(win_w / LEBAR_PAPAN, win_h / TINGGI_LAYAR))
        sw = max(1, int(LEBAR_PAPAN * scale))
        sh = max(1, int(TINGGI_LAYAR * scale))
        ox = (win_w - sw) // 2
        oy = (win_h - sh) // 2
        return scale, ox, oy, sw, sh

    def to_logical(self, win_pos):
        scale, ox, oy, _, _ = self._viewport()
        return (int((win_pos[0] - ox) / scale), int((win_pos[1] - oy) / scale))

    def _set_cursor(self, hand: bool):
        if hand == self._cursor_hand:
            return
        self._cursor_hand = hand
        try:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hand else pygame.SYSTEM_CURSOR_ARROW)
        except Exception:
            pass

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.windowed_size = self.window.get_size()
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.window = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)

    def _active_play_theme(self) -> str:
        if self.play_bg_override in self.unlocked_bgs:
            return self.play_bg_override
        return get_theme_for_level(self.current_level)

    def _build_ui(self):
        th = THEMES[self.home_bg_theme]
        cx = LEBAR_PAPAN // 2

        self.btn_play = UIButton((cx - 115, 275, 230, 58), "PLAY", bg=th["block"], fg=WHITE, icon="play", font_size=24)
        self.btn_setting = UIButton((cx - 115, 350, 230, 52), "SETTING", bg=th["block_2"], fg=WHITE, icon="settings", font_size=20)
        self.btn_exit = UIButton((cx - 115, 418, 230, 52), "EXIT", bg=(210, 75, 85), fg=WHITE, icon="exit", font_size=20)

        self.btn_lvl_back = UIButton((16, 16, 46, 42), "", bg=th["block"], fg=WHITE, radius=12, icon="back")
        self.level_rects = [
            pygame.Rect(30 + (idx % LEVELS_PER_MAP) * 222, 104 + (idx // LEVELS_PER_MAP) * 106, 198, 72)
            for idx in range(TOTAL_LEVELS)
        ]

        pth = THEMES[self._active_play_theme()]
        self.btn_bg_cycle = UIButton((LEBAR_PAPAN - 114, 10, 48, 40), "BG", bg=pth["block_2"], fg=WHITE, radius=12, font_size=14)
        self.btn_pause = UIButton((LEBAR_PAPAN - 58, 10, 44, 40), "", bg=pth["block"], fg=WHITE, radius=12, icon="pause")
        self.btn_minigame = UIButton((14, 626, 218, 36), "TES MINIGAME", bg=pth["block_2"], fg=WHITE, radius=12, font_size=14)
        self.btn_clear_demo = UIButton((248, 626, 218, 36), "SELESAIKAN LEVEL", bg=pth["block"], fg=WHITE, radius=12, font_size=14)

        self.slider_music = UISlider(115, 232, 250, value=self.sound.music_volume, accent=th["block"])
        self.slider_sfx = UISlider(115, 295, 250, value=self.sound.sfx_volume, accent=th["block_2"])
        self.btn_mute = UIButton((115, 332, 250, 40), "MUTE AUDIO: OFF", bg=(105, 110, 130), fg=WHITE, radius=12, font_size=15)
        self.btn_play_bg_mode = UIButton((115, 384, 250, 40), "BG PLAY: AUTO (MAP)", bg=(85, 135, 195), fg=WHITE, radius=12, font_size=14)
        self.btn_unlock_demo = UIButton((115, 436, 250, 40), "DEMO: BUKA SEMUA MAP", bg=(85, 155, 105), fg=WHITE, radius=12, font_size=14)
        self.btn_close_overlay = UIButton((165, 500, 150, 44), "TUTUP", bg=th["block"], fg=WHITE, radius=12, font_size=16)

        self.btn_resume = UIButton((125, 215, 230, 46), "LANJUTKAN", bg=(75, 185, 115), fg=WHITE, radius=14, font_size=18)
        self.btn_restart = UIButton((125, 273, 230, 44), "ULANGI LEVEL", bg=pth["block_2"], fg=WHITE, radius=14, font_size=17)
        self.btn_pause_set = UIButton((125, 329, 230, 44), "SETTING", bg=(125, 125, 155), fg=WHITE, radius=14, font_size=17)
        self.btn_to_levels = UIButton((125, 385, 230, 44), "PILIH LEVEL", bg=pth["block"], fg=WHITE, radius=14, font_size=17)
        self.btn_to_home = UIButton((125, 441, 230, 44), "MENU UTAMA", bg=(205, 75, 85), fg=WHITE, radius=14, font_size=17)

        self.btn_next_lvl = UIButton((125, 335, 230, 48), "LEVEL BERIKUTNYA", bg=(75, 185, 115), fg=WHITE, radius=14, font_size=18)
        self.btn_clear_mini = UIButton((125, 396, 230, 44), "MAIN MINIGAME BONUS", bg=(70, 155, 225), fg=WHITE, radius=14, font_size=15)
        self.btn_clear_menu = UIButton((125, 452, 230, 42), "PILIH LEVEL", bg=(135, 135, 155), fg=WHITE, radius=14, font_size=15)

    def _sync_theme_buttons(self):
        th = THEMES[self.home_bg_theme]
        self.btn_play.bg = th["block"]
        self.btn_setting.bg = th["block_2"]
        self.btn_lvl_back.bg = th["block"]
        self.btn_close_overlay.bg = th["block"]
        self.slider_music.accent = th["block"]
        self.slider_sfx.accent = th["block_2"]

        pth = THEMES[self._active_play_theme()]
        self.btn_bg_cycle.bg = pth["block_2"]
        self.btn_pause.bg = pth["block"]
        self.btn_minigame.bg = pth["block_2"]
        self.btn_clear_demo.bg = pth["block"]
        self.btn_restart.bg = pth["block_2"]
        self.btn_to_levels.bg = pth["block"]

        bg_label = "AUTO (MAP)" if self.play_bg_override is None else self.play_bg_override.upper()
        self.btn_play_bg_mode.text = f"BG PLAY: {bg_label}"

    def show_toast(self, msg: str, duration: float = 2.8):
        self.toast_text = msg
        self.toast_timer = duration

    def set_home_background(self, theme_name: str):
        if theme_name in self.unlocked_bgs:
            self.home_bg_theme = theme_name
            self.home_world = InteractiveWorld(theme_name, self.extra_sfx, mode="full")
            self._sync_theme_buttons()
            self.sound.button_click()
            self.show_toast(f"Background Home diubah ke map {theme_name}!")
        else:
            self.sound.wrong_answer()
            self.show_toast(f"Selesaikan map {theme_name} untuk membuka background ini!")

    def cycle_play_background(self):
        options = [None] + [m for m in THEME_ORDER if m in self.unlocked_bgs]
        cur_idx = options.index(self.play_bg_override) if self.play_bg_override in options else 0
        self.play_bg_override = options[(cur_idx + 1) % len(options)]
        self.play_world = InteractiveWorld(self._active_play_theme(), self.extra_sfx, mode="habitat")
        self._sync_theme_buttons()
        self.sound.button_click()
        if self.play_bg_override is None:
            self.show_toast("Background Play: AUTO (mengikuti map level)")
        else:
            self.show_toast(f"Background Play diganti ke map {self.play_bg_override}!")

    def start_level(self, level: int):
        self.current_level = max(1, min(TOTAL_LEVELS, level))
        map_name = get_theme_for_level(self.current_level)
        self.play_world = InteractiveWorld(self._active_play_theme(), self.extra_sfx, mode="habitat")
        self.board = [[0 for _ in range(JUMLAH)] for _ in range(JUMLAH)]

        rng = random.Random(self.current_level * 99)
        for _ in range(min(6, self.current_level)):
            self.board[rng.randint(0, JUMLAH - 1)][rng.randint(0, JUMLAH - 1)] = -1

        self.state = "PLAY"
        self.overlay = None
        self._sync_theme_buttons()

        if map_name == "Galaxy":
            self.sound.boss_battle()
        else:
            self.sound.background_music()

    def complete_current_level(self):
        self.sound.level_up()
        self.score += 150
        if self.current_level >= self.max_unlocked_level and self.current_level < TOTAL_LEVELS:
            self.max_unlocked_level = self.current_level + 1

        map_name = get_theme_for_level(self.current_level)
        if self.current_level % LEVELS_PER_MAP == 0:
            self.completed_maps.add(map_name)
            if map_name not in self.unlocked_bgs:
                self.unlocked_bgs.add(map_name)
                self.show_toast(f"Map {map_name} selesai! Background {map_name} terbuka!", 3.5)
            else:
                self.show_toast(f"Map {map_name} selesai! Siap lanjut ke map berikutnya!", 3.0)

        if self.current_level == TOTAL_LEVELS:
            self.sound.win()

        self.overlay = "LEVEL_CLEAR"

    def trigger_minigame(self):
        self.sound.mini_game_start()
        result = launch_minigame(
            window=self.window,
            clock=self.clock,
            sound=self.sound,
            theme=THEMES[self._active_play_theme()],
            level=self.current_level,
        )
        if isinstance(result, dict):
            if result.get("quit"):
                self.running = False
                return
            if result.get("won"):
                bonus = result.get("bonus", 100)
                self.score += bonus
                self.sound.correct_answer()
                self.show_toast(f"Minigame Menang! +{bonus} Skor Bonus!")
            else:
                self.sound.wrong_answer()
                self.show_toast("Minigame selesai. Coba lagi nanti!")

    # ------------------------------------------------------------------------
    # EVENT HANDLING & RESPONSIVE CURSOR
    # ------------------------------------------------------------------------
    def _active_buttons(self):
        if self.overlay == "SETTINGS":
            return (self.btn_mute, self.btn_play_bg_mode, self.btn_unlock_demo, self.btn_close_overlay)
        if self.overlay == "PAUSE":
            return (self.btn_resume, self.btn_restart, self.btn_pause_set, self.btn_to_levels, self.btn_to_home)
        if self.overlay == "LEVEL_CLEAR":
            return (self.btn_next_lvl, self.btn_clear_mini, self.btn_clear_menu)
        if self.state == "HOME":
            return (self.btn_play, self.btn_setting, self.btn_exit)
        if self.state == "LEVEL_SELECT":
            return (self.btn_lvl_back,)
        return (self.btn_bg_cycle, self.btn_pause, self.btn_minigame, self.btn_clear_demo)

    def handle_events(self, dt):
        mouse_pos = self.to_logical(pygame.mouse.get_pos())

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                    continue
                if event.key == pygame.K_ESCAPE:
                    if self.overlay == "SETTINGS":
                        self.overlay = "PAUSE" if self.state == "PLAY" else None
                    elif self.overlay == "PAUSE":
                        self.overlay = None
                        self.sound.resume_music()
                    elif self.state == "PLAY":
                        self.overlay = "PAUSE"
                        self.sound.pause_music()
                    elif self.state == "LEVEL_SELECT":
                        self.state = "HOME"
                    continue

            ev_pos = self.to_logical(event.pos) if hasattr(event, "pos") else mouse_pos
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.click_ripples.append({"x": ev_pos[0], "y": ev_pos[1], "r": 4.0, "life": 0.25})

            if self.overlay == "SETTINGS":
                self._handle_settings_event(event, ev_pos)
                continue
            if self.overlay == "PAUSE":
                self._handle_pause_event(event, ev_pos)
                continue
            if self.overlay == "LEVEL_CLEAR":
                self._handle_level_clear_event(event, ev_pos)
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
                elif self.state == "PLAY":
                    any_hover = self.play_world.is_hovering_interactive(mouse_pos)
        self._set_cursor(any_hover)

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
                        self.show_toast(f"Selesaikan Level {lvl - 1} terlebih dahulu!")
                    return

    def _handle_play_event(self, event, pos):
        if self.btn_bg_cycle.handle_event(event, pos):
            self.cycle_play_background()
            return
        if self.btn_pause.handle_event(event, pos):
            self.sound.button_click()
            self.sound.pause_music()
            self.overlay = "PAUSE"
            return
        if self.btn_minigame.handle_event(event, pos):
            self.sound.button_click()
            self.trigger_minigame()
            return
        if self.btn_clear_demo.handle_event(event, pos):
            self.complete_current_level()
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.play_world.handle_click(pos):
                return
            bx, by, cell = self._board_metrics()
            mx, my = pos
            if bx <= mx < bx + cell * JUMLAH and by <= my < by + cell * JUMLAH:
                col, row = (mx - bx) // cell, (my - by) // cell
                if self.board[row][col] != -1:
                    self.board[row][col] = 0 if self.board[row][col] > 0 else random.randint(1, 3)
                    self.sound.block_placed()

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
        if self.btn_play_bg_mode.handle_event(event, pos):
            self.cycle_play_background()
        if self.btn_unlock_demo.handle_event(event, pos):
            self.sound.level_up()
            self.max_unlocked_level = TOTAL_LEVELS
            self.completed_maps = set(THEME_ORDER)
            self.unlocked_bgs = set(THEME_ORDER)
            self.show_toast("Semua 10 Level & 5 Background Map telah dibuka!")
        if self.btn_close_overlay.handle_event(event, pos):
            self.sound.button_click()
            self.overlay = "PAUSE" if self.state == "PLAY" else None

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

    def _handle_level_clear_event(self, event, pos):
        if self.btn_next_lvl.handle_event(event, pos):
            self.sound.button_click()
            next_lvl = self.current_level + 1 if self.current_level < TOTAL_LEVELS else 1
            self.start_level(next_lvl)
        elif self.btn_clear_mini.handle_event(event, pos):
            self.sound.button_click()
            self.trigger_minigame()
        elif self.btn_clear_menu.handle_event(event, pos):
            self.sound.button_click()
            self.overlay = None
            self.state = "LEVEL_SELECT"

    # ------------------------------------------------------------------------
    # LAYOUT & RENDERING KE KANVAS LOGIKA
    # ------------------------------------------------------------------------
    @staticmethod
    def _home_bg_pill_rect(idx):
        w, h, gap = 82, 34, 8
        start_x = (LEBAR_PAPAN - (len(THEME_ORDER) * w + (len(THEME_ORDER) - 1) * gap)) // 2
        return pygame.Rect(start_x + idx * (w + gap), 592, w, h)

    @staticmethod
    def _board_metrics():
        cell = 41
        return (LEBAR_PAPAN - cell * JUMLAH) // 2, 146, cell

    def draw_home(self):
        self.home_world.draw(self.canvas)
        th = THEMES[self.home_bg_theme]
        cx = LEBAR_PAPAN // 2

        bob = math.sin(pygame.time.get_ticks() * 0.003) * 5
        t_sh = self.font_title.render(TITLE, True, tint(th["text"], -40))
        t_mn = self.font_title.render(TITLE, True, th["text"])
        self.canvas.blit(t_sh, t_sh.get_rect(center=(cx + 3, int(128 + bob + 3))))
        self.canvas.blit(t_mn, t_mn.get_rect(center=(cx, int(128 + bob))))

        hints = {
            "Candy": "Klik permen di latar untuk meletuskannya!",
            "Ocean": "Gerakkan kursor / klik air: ikan-ikan akan menjauh!",
            "Forest": "Klik KEPALA monyet di kanan atas agar berteriak!",
            "Lava": "Klik Iblis Lava agar berteriak & menyembur api!",
            "Galaxy": "Klik Golem Kosmik untuk mengeluarkan auranya!",
        }
        hint = self.font_xs.render(hints[self.home_bg_theme], True, th["text"])
        self.canvas.blit(hint, hint.get_rect(center=(cx, 180)))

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

        lbl = self.font_sm.render("BACKGROUND MAP (Selesaikan Map untuk Membuka)", True, th["text"])
        self.canvas.blit(lbl, lbl.get_rect(center=(cx, 569)))

        for idx, name in enumerate(THEME_ORDER):
            pill = self._home_bg_pill_rect(idx)
            unlocked = name in self.unlocked_bgs
            col = THEMES[name]["block"] if unlocked else (130, 130, 140)
            draw_rect_safe(self.canvas, col, pill, border_radius=10)
            if name == self.home_bg_theme:
                draw_rect_safe(self.canvas, WHITE, pill.inflate(4, 4), width=3, border_radius=12)
            txt = self.font_xs.render(name if unlocked else f"{name[:3]} *", True, WHITE)
            self.canvas.blit(txt, txt.get_rect(center=pill.center))

    def draw_level_select(self):
        th = THEMES[self.home_bg_theme]
        self.canvas.fill(th["background"])

        self.btn_lvl_back.draw(self.canvas)
        hdr = self.font_h1.render("PILIH LEVEL", True, th["text"])
        self.canvas.blit(hdr, hdr.get_rect(center=(LEBAR_PAPAN // 2, 36)))
        sub = self.font_xs.render("Tiap 2 Level Berganti Map & Dunia Interaktif", True, th["text"])
        self.canvas.blit(sub, sub.get_rect(center=(LEBAR_PAPAN // 2, 62)))

        mouse_pos = self.to_logical(pygame.mouse.get_pos())
        for map_idx, map_name in enumerate(THEME_ORDER):
            m_th = THEMES[map_name]
            badge = f"MAP {map_idx + 1}: {map_name.upper()}"
            if map_name in self.completed_maps:
                badge += "  [SELESAI]"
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

                self.canvas.blit(self.font_h2.render(f"Level {lvl}", True, tx_col), (draw_r.x + 16, draw_r.y + 12))
                status = "TERBUKA" if unlocked else "TERKUNCI"
                if lvl < self.max_unlocked_level or map_name in self.completed_maps:
                    status = "SELESAI"
                self.canvas.blit(self.font_xs.render(status, True, bd_col if unlocked else tx_col), (draw_r.x + 16, draw_r.y + 40))

                cx_i, cy_i = draw_r.right - 28, draw_r.centery
                if unlocked:
                    pygame.draw.circle(self.canvas, m_th["block"], (cx_i, cy_i), 14)
                    pygame.draw.polygon(self.canvas, WHITE, [(cx_i - 4, cy_i - 6), (cx_i - 4, cy_i + 6), (cx_i + 6, cy_i)])
                else:
                    pygame.draw.arc(self.canvas, (95, 95, 105), pygame.Rect(cx_i - 7, cy_i - 14, 14, 14), 0, math.pi, 3)
                    draw_rect_safe(self.canvas, (95, 95, 105), pygame.Rect(cx_i - 9, cy_i - 6, 18, 14), border_radius=3)

    def draw_play(self):
        active_theme = self._active_play_theme()
        th = THEMES[active_theme]
        level_map = get_theme_for_level(self.current_level)

        self.play_world.draw(self.canvas)

        map_info = level_map if active_theme == level_map else f"{level_map} (BG:{active_theme})"
        self.canvas.blit(self.font_h2.render(f"Lv.{self.current_level} | {map_info}", True, th["text"]), (14, 12))
        self.canvas.blit(self.font_sm.render(f"Skor: {self.score}", True, th["block"]), (14, 35))

        self.btn_bg_cycle.draw(self.canvas)
        self.btn_pause.draw(self.canvas)

        bx, by, cell = self._board_metrics()
        frame = pygame.Rect(bx - 6, by - 6, cell * JUMLAH + 12, cell * JUMLAH + 12)
        draw_rect_safe(self.canvas, tint(th["empty"], -20), frame, border_radius=14)
        draw_rect_safe(self.canvas, th["obstacle"], frame, width=2, border_radius=14)

        palette = {1: th["block"], 2: th["block_2"], 3: th["block_3"], -1: th["obstacle"]}
        for r in range(JUMLAH):
            for c in range(JUMLAH):
                val = self.board[r][c]
                col = th["empty"] if val == 0 else palette[val]
                cr = pygame.Rect(bx + c * cell + 2, by + r * cell + 2, cell - 4, cell - 4)
                draw_rect_safe(self.canvas, col, cr, border_radius=6)
                if val > 0:
                    draw_rect_safe(self.canvas, tint(col, 35), cr.inflate(-10, -10), border_radius=3)

        tray_y = LEBAR_PAPAN
        tray_col = tint(th["background"], 12 if is_dark(th["background"]) else -12)
        pygame.draw.rect(self.canvas, tray_col, (0, tray_y, LEBAR_PAPAN, TINGGI_AREA_BALOK))
        pygame.draw.line(self.canvas, th["obstacle"], (0, tray_y), (LEBAR_PAPAN, tray_y), 2)

        sample_shapes = [
            ([(0, 0), (1, 0), (0, 1)], th["block"]),
            ([(0, 0), (1, 0), (2, 0)], th["block_2"]),
            ([(0, 0), (1, 0), (0, 1), (1, 1)], th["block_3"]),
        ]
        for i in range(3):
            slot = pygame.Rect(i * LEBAR_SLOT + 10, tray_y + 14, LEBAR_SLOT - 20, 122)
            draw_rect_safe(self.canvas, th["empty"], slot, border_radius=14)
            shape, col = sample_shapes[i]
            ox, oy = slot.centerx - 24, slot.centery - 20
            for dx, dy in shape:
                draw_rect_safe(self.canvas, col, pygame.Rect(ox + dx * 22, oy + dy * 22, 19, 19), border_radius=5)

        self.btn_minigame.draw(self.canvas)
        self.btn_clear_demo.draw(self.canvas)

    def draw_overlay(self):
        if not self.overlay:
            return
        dim = pygame.Surface((LEBAR_PAPAN, TINGGI_LAYAR), pygame.SRCALPHA)
        dim.fill((10, 10, 20, 175))
        self.canvas.blit(dim, (0, 0))

        card = pygame.Rect(55, 130, LEBAR_PAPAN - 110, 445)
        draw_rect_safe(self.canvas, (36, 38, 56), card, border_radius=20)
        draw_rect_safe(self.canvas, (110, 115, 150), card, width=2, border_radius=20)
        cx = LEBAR_PAPAN // 2

        if self.overlay == "SETTINGS":
            t = self.font_h1.render("SETTINGS", True, WHITE)
            self.canvas.blit(t, t.get_rect(center=(cx, 168)))
            self.canvas.blit(self.font_sm.render(f"Volume Musik: {int(self.slider_music.value * 100)}%", True, WHITE), (115, 205))
            self.canvas.blit(self.font_sm.render(f"Volume SFX: {int(self.slider_sfx.value * 100)}%", True, WHITE), (115, 268))
            self.slider_music.draw(self.canvas)
            self.slider_sfx.draw(self.canvas)
            self.btn_mute.draw(self.canvas)
            self.btn_play_bg_mode.draw(self.canvas)
            self.btn_unlock_demo.draw(self.canvas)
            self.btn_close_overlay.draw(self.canvas)

        elif self.overlay == "PAUSE":
            t = self.font_h1.render("GAME PAUSED", True, WHITE)
            self.canvas.blit(t, t.get_rect(center=(cx, 172)))
            self.btn_resume.draw(self.canvas)
            self.btn_restart.draw(self.canvas)
            self.btn_pause_set.draw(self.canvas)
            self.btn_to_levels.draw(self.canvas)
            self.btn_to_home.draw(self.canvas)

        elif self.overlay == "LEVEL_CLEAR":
            map_now = get_theme_for_level(self.current_level)
            t = self.font_h1.render(f"LEVEL {self.current_level} SELESAI!", True, (255, 225, 110))
            self.canvas.blit(t, t.get_rect(center=(cx, 185)))

            if self.current_level < TOTAL_LEVELS:
                next_map = get_theme_for_level(self.current_level + 1)
                msg1 = f"Map Berikutnya: {next_map}" if next_map != map_now else f"Lanjut di Map {map_now}"
            else:
                msg1 = "SELAMAT! SEMUA MAP TAMAT!"

            t1 = self.font_h2.render(msg1, True, WHITE)
            self.canvas.blit(t1, t1.get_rect(center=(cx, 240)))

            if self.current_level % LEVELS_PER_MAP == 0:
                t2 = self.font_sm.render(f"Background '{map_now}' kini bisa diganti!", True, (130, 245, 175))
                self.canvas.blit(t2, t2.get_rect(center=(cx, 278)))

            self.btn_next_lvl.draw(self.canvas)
            self.btn_clear_mini.draw(self.canvas)
            self.btn_clear_menu.draw(self.canvas)

    def draw_toast_and_ripples(self):
        for rp in self.click_ripples:
            alpha = int(max(0, min(255, (rp["life"] / 0.25) * 180)))
            r = int(rp["r"])
            if r > 1:
                s = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(s, (255, 255, 255, alpha), (r + 2, r + 2), r, 2)
                self.canvas.blit(s, (int(rp["x"] - r - 2), int(rp["y"] - r - 2)))

        if self.toast_timer > 0 and self.toast_text:
            t = self.font_xs.render(self.toast_text, True, WHITE)
            box = t.get_rect(center=(LEBAR_PAPAN // 2, 654)).inflate(22, 12)
            draw_rect_safe(self.canvas, (25, 28, 42), box, border_radius=12)
            draw_rect_safe(self.canvas, (255, 215, 100), box, width=2, border_radius=12)
            self.canvas.blit(t, t.get_rect(center=box.center))

    def present(self):
        active_bg = THEMES[self._active_play_theme() if self.state == "PLAY" else self.home_bg_theme]["background"]
        self.window = pygame.display.get_surface() or self.window
        self.window.fill(tint(active_bg, -35))

        _, ox, oy, sw, sh = self._viewport()
        if (sw, sh) == (LEBAR_PAPAN, TINGGI_LAYAR):
            self.window.blit(self.canvas, (ox, oy))
        else:
            try:
                scaled = pygame.transform.smoothscale(self.canvas, (sw, sh))
            except Exception:
                scaled = pygame.transform.scale(self.canvas, (sw, sh))
            self.window.blit(scaled, (ox, oy))
        pygame.display.flip()

    def run(self):
        while self.running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            mouse_pos = self.to_logical(pygame.mouse.get_pos())

            self.handle_events(dt)

            if self.toast_timer > 0:
                self.toast_timer = max(0.0, self.toast_timer - dt)

            for rp in self.click_ripples[:]:
                rp["life"] -= dt
                rp["r"] += 110 * dt
                if rp["life"] <= 0:
                    self.click_ripples.remove(rp)

            if self.overlay is None:
                if self.state == "HOME":
                    self.home_world.update(dt, mouse_pos)
                elif self.state == "PLAY":
                    self.play_world.update(dt, mouse_pos)

            if self.state == "HOME":
                self.draw_home()
            elif self.state == "LEVEL_SELECT":
                self.draw_level_select()
            elif self.state == "PLAY":
                self.draw_play()

            self.draw_overlay()
            self.draw_toast_and_ripples()
            self.present()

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
