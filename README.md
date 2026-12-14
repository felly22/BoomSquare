# BoomSquare

Game puzzle blok edukatif berbasis Python dan Pygame.
Proyek UAS Pemrograman Dasar, Program Studi Sains Data, FMIPA Unesa.

## Anggota Kelompok
- [Felisha Asri Antoro ] - logika papan, balok, boss, mini game Matematika, readme
- [Bagus Febrian ] - screen, levels, quiz, data manager, minigame
- [Naura Ayu Anindya ] - Tema warna 5 dunia,bank soal, gambar & suara

## Tentang Game
Pemain menyeret tiga balok ke papan 8x8. Baris atau kolom yang penuh akan terhapus
dan memberi skor. Ada 10 level di 5 dunia bertema, balok bom, permata, rintangan,
dan boss dengan skill acak. Di antara dunia, pemain memainkan mini game:
Matematika, Tebak Gambar, Tebak Brand, dan Memory Card.

## Cara Menjalankan
1. Pasang Python dari python.org
2. Pasang Pygame: `pip install pygame-ce`
3. Unduh repositori ini (Code, lalu Download ZIP) dan ekstrak
4. Buka Command Prompt di folder hasil ekstrak, lalu jalankan:
   `py main.py` (atau `python main.py`)

## Cara Bermain
- Tekan dan tahan mouse pada balok di bawah papan, seret ke papan, lalu lepas.
- Penuhi satu baris atau kolom agar terhapus.
- Balok bom meledak dan membersihkan area 3x3.
- Kalahkan boss dengan menghapus garis sebanyak mungkin.

## File Utama
| File | Fungsi |
| --- | --- |
| `main.py` | Program utama (game lengkap) |
| `data_manager.py` | Pengolahan file: baca dan tulis data game |
| `data/save.json` | Kemajuan pemain (level terbuka, bintang) |
| `data/highscore.txt` | Skor tertinggi |
| `data/soal.csv` | Bank soal |

File lain di repositori ini adalah versi awal dan bahan pengembangan.
