"""
data_manager.py - Pengolahan file BoomSquare.

Tiga jenis file di folder data/:
  save.json      -> kemajuan pemain (level terbuka, bintang)   [baca + tulis]
  highscore.txt  -> skor tertinggi                              [baca + tulis]
  soal.csv       -> bank soal kuis                              [baca]
"""
import csv
import json
import os
import random

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
FILE_SAVE = os.path.join(FOLDER, "save.json")
FILE_HIGHSCORE = os.path.join(FOLDER, "highscore.txt")
FILE_SOAL = os.path.join(FOLDER, "soal.csv")


def _pastikan_folder():
    os.makedirs(FOLDER, exist_ok=True)


# ---------------------------------------------------------------- save.json
def progres_awal():
    """Data kemajuan untuk pemain baru."""
    return {
        "max_unlocked_level": 1,
        "level_stars": {},
        "completed_maps": [],
        "unlocked_bgs": [],
    }


def muat_progres():
    """Baca save.json. Bila file belum ada atau rusak, kembalikan data awal."""
    data = progres_awal()
    try:
        with open(FILE_SAVE, "r", encoding="utf-8") as f:
            isi = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return data

    if isinstance(isi.get("max_unlocked_level"), int):
        data["max_unlocked_level"] = max(1, isi["max_unlocked_level"])

    bintang = isi.get("level_stars", {})
    if isinstance(bintang, dict):
        for kunci, nilai in bintang.items():
            try:
                data["level_stars"][int(kunci)] = int(nilai)
            except (TypeError, ValueError):
                continue

    for nama in ("completed_maps", "unlocked_bgs"):
        if isinstance(isi.get(nama), list):
            data[nama] = [str(x) for x in isi[nama]]
    return data


def simpan_progres(data):
    """Tulis kemajuan ke save.json."""
    _pastikan_folder()
    isi = {
        "max_unlocked_level": int(data["max_unlocked_level"]),
        "level_stars": {str(k): int(v) for k, v in data["level_stars"].items()},
        "completed_maps": sorted(data["completed_maps"]),
        "unlocked_bgs": sorted(data["unlocked_bgs"]),
    }
    with open(FILE_SAVE, "w", encoding="utf-8") as f:
        json.dump(isi, f, indent=2, ensure_ascii=False)


# ------------------------------------------------------------ highscore.txt
def muat_highscore():
    try:
        with open(FILE_HIGHSCORE, "r", encoding="utf-8") as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError, OSError):
        return 0


def simpan_highscore(skor):
    """Simpan skor hanya bila lebih besar dari rekor lama. Mengembalikan rekor terbaru."""
    rekor = muat_highscore()
    if skor > rekor:
        _pastikan_folder()
        with open(FILE_HIGHSCORE, "w", encoding="utf-8") as f:
            f.write(str(int(skor)))
        return int(skor)
    return rekor


# ----------------------------------------------------------------- soal.csv
def muat_soal():
    """Baca soal.csv. Kolom: pertanyaan,a,b,c,d,jawaban (jawaban = a/b/c/d)."""
    daftar = []
    try:
        with open(FILE_SOAL, "r", encoding="utf-8", newline="") as f:
            for baris in csv.DictReader(f):
                jawaban = (baris.get("jawaban") or "").strip().lower()
                if jawaban not in ("a", "b", "c", "d"):
                    continue
                daftar.append({
                    "pertanyaan": (baris.get("pertanyaan") or "").strip(),
                    "pilihan": [(baris.get(k) or "").strip() for k in ("a", "b", "c", "d")],
                    "benar": "abcd".index(jawaban),
                })
    except (FileNotFoundError, OSError):
        pass
    return daftar


def ambil_soal_acak(jumlah=1):
    """Ambil soal acak tanpa pengulangan."""
    semua = muat_soal()
    random.shuffle(semua)
    return semua[:jumlah]


if __name__ == "__main__":
    # Uji cepat: python data_manager.py
    print("Soal terbaca :", len(muat_soal()))
    print("Highscore    :", muat_highscore())
    print("Progres      :", muat_progres())
