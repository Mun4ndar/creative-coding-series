"""Build the native sky renderer, then stream RGB frames directly to FFmpeg."""

import argparse
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import ctypes as ct
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image
import editor

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "Golden_Willow_Batanghari.mp4"


def prepare(events):
    compiler = shutil.which("g++") or shutil.which("clang++")
    if not compiler:
        raise SystemExit("Pasang g++ atau clang++ yang mendukung C++17. Lihat README.md.")
    build = ROOT / ".build"
    build.mkdir(exist_ok=True)
    source = ROOT / "sky.cpp"
    suffix = {"win32": ".dll", "darwin": ".dylib"}.get(sys.platform, ".so")
    libpath = build / ("sky" + suffix)
    print("Menyiapkan langit dan sungai…", flush=True)
    flags = ["-std=c++17", "-O3", "-ffast-math"]
    if sys.platform == "win32":
        flags += ["-shared", "-static-libgcc", "-static-libstdc++"]
    else:
        flags += ["-dynamiclib" if sys.platform == "darwin" else "-shared", "-fPIC"]
    subprocess.run([compiler, *flags, str(source), "-o", str(libpath)], check=True)
    lib = ct.CDLL(str(libpath))
    lib.setup.argtypes = [ct.c_char_p]
    lib.setup.restype = None
    lib.frame.argtypes = [ct.c_float, ct.c_void_p]
    lib.frame.restype = None
    timeline = "".join(" ".join(map(str, row)) + "\n" for row in events)
    lib.setup(timeline.encode("ascii"))
    return lib


def frame(lib, t):
    buf = ct.create_string_buffer(1080 * 1112 * 3)
    lib.frame(t, buf)
    return buf.raw + editor.draw(t).tobytes()


def encode(lib, seconds, fps, audio, dest):
    # Keep a bounded queue so the 1080 frames never accumulate in memory.
    workers = min(4, os.cpu_count() or 1)
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1080x1920",
        "-r",
        str(fps),
        "-i",
        "pipe:0",
    ]
    if audio:
        cmd += ["-i", str(audio), "-c:a", "aac", "-b:a", "192k"]
    cmd += [
        "-vf",
        "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
        "-c:v",
        "libx264",
        "-crf",
        "15",
        "-preset",
        "veryfast",
        "-threads",
        "4",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-g",
        str(2 * fps),
        "-movflags",
        "+faststart",
        str(dest),
    ]
    total = round(seconds * fps)
    with ThreadPoolExecutor(workers) as pool, subprocess.Popen(
        cmd, stdin=subprocess.PIPE
    ) as proc:
        with proc.stdin as pipe:
            pending = deque()
            for i in range(total + workers):
                if i < total:
                    pending.append(pool.submit(frame, lib, i / fps))
                if i >= workers:
                    pipe.write(pending.popleft().result())
                    done = i - workers + 1
                    if done % fps == 0:
                        print(f"{done}/{total} bingkai", flush=True)
        if proc.wait():
            raise SystemExit("FFmpeg gagal merender video.")


def run(events, seconds):
    parser = argparse.ArgumentParser(description="Golden Willow • Batanghari")
    parser.add_argument(
        "--preview",
        type=float,
        nargs="?",
        const=3.6,
        metavar="DETIK",
        help="Simpan satu gambar, secara bawaan pada detik 3.6.",
    )
    parser.add_argument(
        "--fps", type=int, choices=(30, 60), default=60, help="Jumlah bingkai per detik."
    )
    parser.add_argument("--silent", action="store_true", help="Buat MP4 tanpa efek suara.")
    args = parser.parse_args()
    if args.preview is not None and not 0 <= args.preview < seconds:
        parser.error(f"Waktu pratinjau harus antara 0 dan kurang dari {seconds} detik.")
    if args.preview is None and not shutil.which("ffmpeg"):
        parser.error("Pasang FFmpeg dengan libx264 atau gunakan --preview.")
    lib = prepare(events)
    if args.preview is not None:
        path = ROOT / "preview.png"
        Image.frombytes("RGB", (1080, 1920), frame(lib, args.preview)).save(path)
        print(path)
        return
    with TemporaryDirectory(dir=ROOT / ".build") as folder:
        audio = None
        if not args.silent:
            from sound import synthesize

            audio = Path(folder) / "sound.wav"
            synthesize(events, seconds, audio)
        temp = Path(folder) / "film.mp4"
        encode(lib, seconds, args.fps, audio, temp)
        temp.replace(OUTPUT)
    print(OUTPUT)
