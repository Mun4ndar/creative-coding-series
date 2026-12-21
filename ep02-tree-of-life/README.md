[← Creative Coding Series](../README.md)

# Tree of Life · Episode 02

Python menggambar animasi dari awal. Pillow membentuk gambar dan teks, NumPy menghitung pola cahaya, lalu FFmpeg menyusun semua bingkai menjadi video vertikal.

## Coba satu gambar

Gunakan Python 3.11 atau 3.12. Buka PowerShell di folder yang berisi `tree_of_life.py`. Semua perintah berikut dijalankan dari folder ini.

```powershell
python -m pip install -r requirements.txt
python preview.py
```

Buka **preview.png** untuk melihat adegan pada detik ke-16,8. Tahap ini bisa dijalankan tanpa FFmpeg.

## Render video

Pasang [FFmpeg](https://ffmpeg.org/download.html) dengan dukungan `libx264`. Di Windows, tambahkan folder yang berisi `ffmpeg.exe` ke PATH, lalu buka ulang PowerShell di folder proyek.

```powershell
ffmpeg -version
python tree_of_life.py
```

Saat progres mencapai **18 / 18**, tunggu sampai program menampilkan lokasi **Tree_of_Life_Ep02.mp4**. Video berdurasi 18 detik dengan resolusi 1080 × 1920 dan 60 fps. Salin hasil yang ingin disimpan sebelum menjalankan ulang karena file dengan nama yang sama akan ditimpa.

### Musik opsional

Secara bawaan video dibuat tanpa suara. Untuk menambahkan musik, letakkan audio yang boleh kamu gunakan dengan nama `music.m4a` di samping `tree_of_life.py`, lalu jalankan kembali perintah render. Gunakan klip sepanjang 18 detik atau lebih. Program mengambil 18 detik pertama. Berkas musik tidak disertakan dalam unduhan.

## Ubah animasimu

Buka [tree_of_life.py](tree_of_life.py), lalu coba satu perubahan dan jalankan kembali `python preview.py`.

| Bagian kode | Yang bisa kamu ubah |
| --- | --- |
| `gold` dan `ruby` | Warna bintang dan hiasan dalam format heksadesimal |
| `night.snow(flakes=720)` | Jumlah kepingan salju |
| `night.greet(...)` | Judul dan pesan Natal |
| `night.render(seconds=18, fps=60)` | Gunakan `fps=30` untuk membuat video dengan setengah jumlah bingkai |

Pertahankan susunan baris dan gunakan kalimat pendek saat mengganti ucapan. Efek mengetik mengikuti nomor baris di [editor.py](editor.py). Jika kamu menambah atau menghapus baris, sesuaikan juga tabel waktu `ends` di file tersebut.

## Cara kerja

- [tree_of_life.py](tree_of_life.py) mengatur urutan pertumbuhan pohon, hiasan, lampu, bintang, dan ucapan.
- [christmas.py](christmas.py) menggambar pemandangan dan mengirim bingkai ke FFmpeg.
- [editor.py](editor.py) membaca kode utama dan menggambar panel dengan kursor, warna sintaks, serta efek mengetik.
- [preview.py](preview.py) menyimpan satu bingkai untuk memeriksa perubahan dengan cepat.

## Font

Font disertakan bersama lisensi SIL Open Font License 1.1 masing-masing.

[Cormorant Garamond](fonts/cormorant-garamond-OFL.txt) · [DM Mono](fonts/dm-mono-OFL.txt) · [DM Sans](fonts/dm-sans-OFL.txt)
