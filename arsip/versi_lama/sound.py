import math
import os
import random
import struct
import sys
import wave

import pygame

SOUND_DIR = os.path.join("assets", "sounds")
EXTENSIONS = (".ogg", ".mp3", ".wav")

# Daftar SFX: nama -> volume (0.0 - 1.0)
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


# 1) PEMBUAT SUARA PLACEHOLDER (hanya dipakai kalau file belum ada)
_RATE = 22050


def _tone(f0, f1, dur, vol=0.5, shape="sine", decay=3.0):
    n = int(_RATE * dur)
    out, phase = [], 0.0
    for i in range(n):
        t = i / n
        phase += 2 * math.pi * (f0 + (f1 - f0) * t) / _RATE
        s = math.sin(phase)
        if shape == "square":
            s = 0.6 if s >= 0 else -0.6
        env = math.exp(-decay * t) * min(1.0, i / 80)
        out.append(s * env * vol)
    return out


def _seq(notes, dur, vol=0.45, shape="sine", decay=2.0):
    out = []
    for f in notes:
        out += _tone(f, f, dur, vol, shape, decay)
    return out


def _write(path, samples):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(_RATE)
        w.writeframes(b"".join(
            struct.pack("<h", int(max(-1, min(1, s)) * 32767)) for s in samples))


def _music_loop(melody_notes, bass_notes, step, shape, seed):
    """Gabungkan melodi + bass menjadi satu loop musik."""
    rnd = random.Random(seed)
    mel, bass = [], []
    for i in range(32):
        f = rnd.choice(melody_notes)
        mel += _tone(f, f, step, 0.30, shape, 2.5)
        b = bass_notes[(i // 4) % len(bass_notes)]
        bass += _tone(b, b, step, 0.25, "sine", 1.5)
    return [(a + b) for a, b in zip(mel, bass)]


def _build_placeholder(name):
    """Return list sample untuk suara bernama `name`."""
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
    if name == "bgm":   # tenang, tangga nada C pentatonik
        return _music_loop((523, 587, 659, 784, 880), (131, 175, 196, 147), 0.25, "sine", 7)
    if name == "boss":  # tegang, cepat, nada minor
        return _music_loop((440, 523, 587, 659, 698), (110, 110, 131, 98), 0.15, "square", 3)
    return []

# 2) SOUND MANAGER
def resource_path(rel):
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, rel)


class SoundManager:
    def __init__(self, music_volume=0.4, sfx_volume=1.0):
        # Kalau game utama sudah memanggil pygame.init(), pre_init ini diabaikan.
        if not pygame.mixer.get_init():
            pygame.mixer.pre_init(44100, -16, 2, 512)
            pygame.mixer.init()
        pygame.mixer.set_num_channels(16)

        self.music_volume = music_volume
        self.sfx_volume = sfx_volume
        self.muted = False
        self.current_music = None
        self.sfx = {}

        os.makedirs(SOUND_DIR, exist_ok=True)
        for name, vol in SFX_VOLUMES.items():
            path = self._find_or_create(name)
            snd = pygame.mixer.Sound(path)
            snd.set_volume(vol)
            self.sfx[name] = snd
        self.music_paths = {n: self._find_or_create(n) for n in MUSIC_NAMES}

        pygame.mixer.music.set_volume(self.music_volume)

    # ---- file helper -------------------------------------------------------
    def _find_or_create(self, name):
        for ext in EXTENSIONS:
            p = resource_path(os.path.join(SOUND_DIR, name + ext))
            if os.path.exists(p):
                return p
        p = os.path.join(SOUND_DIR, name + ".wav")   # buat placeholder
        _write(p, _build_placeholder(name))
        return p

    # ---- fungsi dasar ------------------------------------------------------
    def play_sfx(self, name):
        if self.muted or name not in self.sfx:
            return
        ch = self.sfx[name].play()
        if ch:
            ch.set_volume(self.sfx_volume)

    def play_music(self, name, loop=True, fade_ms=500):
        """Putar musik (bgm / boss). Kalau sudah main, tidak diulang dari awal."""
        if name == self.current_music and pygame.mixer.music.get_busy():
            return
        pygame.mixer.music.fadeout(200) if pygame.mixer.music.get_busy() else None
        pygame.mixer.music.load(self.music_paths[name])
        pygame.mixer.music.set_volume(0 if self.muted else self.music_volume)
        pygame.mixer.music.play(-1 if loop else 0, fade_ms=fade_ms)
        self.current_music = name

    def stop_music(self, fade_ms=500):
        pygame.mixer.music.fadeout(fade_ms)
        self.current_music = None

    def pause_music(self):
        pygame.mixer.music.pause()

    def resume_music(self):
        pygame.mixer.music.unpause()

    # ---- volume & mute -----------------------------------------------------
    def set_music_volume(self, v):
        self.music_volume = max(0.0, min(1.0, v))
        if not self.muted:
            pygame.mixer.music.set_volume(self.music_volume)

    def set_sfx_volume(self, v):
        self.sfx_volume = max(0.0, min(1.0, v))

    def toggle_mute(self):
        self.muted = not self.muted
        pygame.mixer.music.set_volume(0 if self.muted else self.music_volume)
        if self.muted:
            pygame.mixer.stop()
        return self.muted

    # ---- fungsi per event (tinggal dipanggil dari game) -------------------
    def background_music(self):      # Musik selama permainan
        self.play_music("bgm")

    def button_click(self):          # Saat tombol ditekan
        self.play_sfx("click")

    def block_placed(self):          # Saat balok diletakkan
        self.play_sfx("place")

    def block_cleared(self):         # Saat baris/kolom berhasil dihapus
        self.play_sfx("clear")

    def level_up(self):              # Saat naik level
        self.play_sfx("levelup")

    def mini_game_start(self):       # Saat mini game dimulai
        self.play_sfx("minigame")

    def correct_answer(self):        # Saat jawaban benar
        self.play_sfx("correct")

    def wrong_answer(self):          # Saat jawaban salah
        self.play_sfx("wrong")

    def boss_battle(self):           # Musik khusus melawan boss
        self.play_music("boss")

    def end_boss_battle(self):       # Kembali ke musik biasa
        self.play_music("bgm")

    def win(self):                   # Saat menang
        self.stop_music(300)
        self.play_sfx("win")

    def game_over(self):             # Saat kalah
        self.stop_music(300)
        self.play_sfx("gameover")

# 3) DEMO: python sound_manager.py  -> tekan tombol untuk mencoba tiap suara
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((520, 400))
    pygame.display.set_caption("Tes Sound BlockPop")
    font = pygame.font.SysFont("arial", 20)
    sm = SoundManager()

    keys = {
        pygame.K_1: ("Background Music", sm.background_music),
        pygame.K_2: ("Button Click", sm.button_click),
        pygame.K_3: ("Block Placement", sm.block_placed),
        pygame.K_4: ("Block Clear", sm.block_cleared),
        pygame.K_5: ("Level Up", sm.level_up),
        pygame.K_6: ("Mini Game", sm.mini_game_start),
        pygame.K_7: ("Correct Answer", sm.correct_answer),
        pygame.K_8: ("Wrong Answer", sm.wrong_answer),
        pygame.K_9: ("Boss Battle", sm.boss_battle),
        pygame.K_0: ("Win", sm.win),
        pygame.K_g: ("Game Over", sm.game_over),
        pygame.K_s: ("Stop Musik", sm.stop_music),
        pygame.K_m: ("Mute / Unmute", sm.toggle_mute),
    }
    clock = pygame.time.Clock()
    running = True
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                running = False
            elif e.type == pygame.KEYDOWN and e.key in keys:
                keys[e.key][1]()
        screen.fill((25, 28, 48))
        for i, (label, _) in enumerate(keys.values()):
            key = pygame.key.name(list(keys.keys())[i]).upper()
            screen.blit(font.render(f"[{key}]  {label}", True, (235, 238, 255)), (30, 20 + i * 28))
        pygame.display.flip()
        clock.tick(30)
    pygame.quit()
