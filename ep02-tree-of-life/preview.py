"""Render satu gambar tanpa menjalankan FFmpeg."""

from pathlib import Path
from tree_of_life import night

if __name__ == "__main__":
    night.prepare()
    night.frame(16.8).save(Path(__file__).with_name("preview.png"))
