# Golden Willow · Batanghari 🎆

Kembang api di atas Sungai Batanghari, Jambi. Satu roket melesat dari tepi air, lalu pecah menjadi 390 jejak emas. Di bawahnya, panel editor mengetik isi [fireworks.py](fireworks.py) mengikuti waktu peluncuran.

[**Jalankan di Google Colab**](https://colab.research.google.com/github/Mun4ndar/creative-coding-series/blob/main/golden-willow-batanghari/Golden_Willow.ipynb) · [**Unduh ZIP khusus Golden Willow**](https://github.com/Mun4ndar/creative-coding-series/raw/refs/heads/main/downloads/Golden_Willow_Batanghari.zip) · [Semua proyek](https://github.com/Mun4ndar/creative-coding-series)

<p align="center">
  <img src="batanghari.webp" width="270" alt="Kembang api di atas jembatan dan pantulan cahaya di sungai, dengan editor Python di bawahnya">
</p>

**MP4 vertikal** · 1080 × 1920 piksel · 18 detik · 30 atau 60 fps

Program menghasilkan sendiri bunyi peluncuran, ledakan, dan ketikan. Lagu latar dari Reels tidak disertakan.

## Coba lewat HP

1. Buka [notebook Colab](https://colab.research.google.com/github/Mun4ndar/creative-coding-series/blob/main/golden-willow-batanghari/Golden_Willow.ipynb). Masuk dengan akun Google bila diminta.
2. Jalankan sel dari atas ke bawah dengan tombol ▶. Tunggu setiap sel selesai.
3. Di bagian pratinjau, coba ganti warna emas menjadi `#A78BFA` untuk melihat efek ungu. Untuk melihat ledakan terakhir, pilih detik `14.5`.
4. Pilih 30 atau 60 fps, jalankan render, lalu unduh MP4 melalui sel terakhir sebelum sesi berakhir.

## Jalankan di komputer

Ekstrak ZIP dan buka terminal di folder berisi `fireworks.py`. Gunakan Python 3.11 atau 3.12, kompiler C++17 dan FFmpeg dengan dukungan libx264. Program mengompilasi `sky.cpp` secara otomatis saat dijalankan.

**Windows** · Gunakan Python 64-bit, MinGW-w64 g++ 64-bit dan FFmpeg. Tambahkan folder `bin` masing-masing ke PATH. Buka PowerShell baru, lalu periksa instalasi.

```powershell
python --version
g++ --version
ffmpeg -version
python -m pip install -r requirements.txt
python fireworks.py --preview 5.3
```

**Ubuntu atau Debian** · Jalankan dari folder proyek.

```bash
sudo apt install python3-venv g++ ffmpeg
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python fireworks.py --preview 5.3
```

Buka `preview.png` untuk memeriksa satu bingkai. Kalau gambar sudah sesuai, jalankan salah satu perintah berikut.

| Hasil | Perintah |
| --- | --- |
| Video 60 fps dengan suara | `python fireworks.py` |
| Video 30 fps dengan suara | `python fireworks.py --fps 30` |
| Video tanpa suara | `python fireworks.py --silent` |

Hasil tersimpan sebagai **Golden_Willow_Batanghari.mp4**. Render berikutnya mengganti video sebelumnya. Salin video terlebih dahulu jika ingin menyimpan beberapa versi.

## Pelajari kodenya

```python
star = sky.launch(0.1, rise=3.1)
star.willow(gold, rays=390)
star.peony(jade, delay=0.55)
star.ring(rose, delay=0.95)
```

Roket pertama berangkat pada detik 0,1 dan naik selama 3,1 detik. Ledakan emas muncul pada detik 3,2. Ledakan hijau menyusul 0,55 detik kemudian, lalu cincin merah muda muncul pada detik 4,15. Coba ubah `rays=390` menjadi `rays=120` dan bandingkan hasilnya.

| File | Peran |
| --- | --- |
| [fireworks.py](fireworks.py) | Mengatur warna dan waktu peluncuran. Ini kode yang diketik di video. |
| [river.py](river.py) | Mengubah perintah Python menjadi daftar peristiwa. |
| [sky.cpp](sky.cpp) | Menggambar jembatan, partikel, jejak cahaya, dan riak air. |
| [editor.py](editor.py) | Menyusun panel editor, kursor, dan urutan ketikan. |
| [sound.py](sound.py) | Membuat suara stereo dengan NumPy dan SciPy. |
| [render.py](render.py) | Menggabungkan gambar dan audio dengan FFmpeg. |

Font DM Mono disertakan bersama [lisensi SIL Open Font License 1.1](fonts/OFL.txt).
