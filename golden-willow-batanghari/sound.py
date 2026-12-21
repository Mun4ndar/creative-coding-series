"""Generate stereo fireworks and keystrokes without samples or recorded music."""

import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import write
from editor import keytimes

sr = 48000


def synthesize(events, seconds, destination):
    r = np.random.default_rng(44)
    out = np.zeros((round(seconds * sr), 2))

    def band(n, l, h):
        z = sosfilt(butter(2, [l, h], fs=sr, btype="bandpass", output="sos"), r.normal(size=n))
        return z / (np.std(z) + 1e-8)

    def add(t, x, p=0):
        k = max(0, round(sr * t))
        n = min(len(out) - k, len(x))
        if n <= 0:
            return
        out[k : k + n] += x[:n, None] * np.sqrt([1 - p, 1 + p])

    def times(d):
        return np.arange(int(d * sr)) / sr

    def crack(t, vol, pan):
        x = times(0.043)
        z = band(len(x), 820, 6400) * np.exp(-x * 380) + 0.53 * band(
            len(x), 230, 1100
        ) * np.exp(-x * 104)
        add(t, vol * z, pan)

    def boom(t, vol, pan):
        u = times(2)
        lo = band(len(u), 37, 115)
        sub = np.sin(2 * np.pi * (47 * u - 2.1 * np.exp(-u * 37)))
        fx = (
            (lo * 0.39 + sub * 0.46) * np.exp(-u * 4)
            + 0.36 * band(len(u), 115, 470) * np.exp(-9 * u)
            + 0.42 * band(len(u), 610, 4000) * np.exp(-69 * u)
        )
        fx *= 1 - np.exp(-u * 2700)
        add(t, vol * fx, pan)
        for i in range(4):
            add(
                t + r.uniform(0.093, 0.33),
                vol * fx * r.uniform(0.06, 0.16),
                r.uniform(-0.84, 0.84),
            )

    for event in events:
        k, t, x, y, count, _, _, _, rise = event
        p = np.clip((x - 540) / 490, -0.98, 0.98)
        if k == 0:
            u = times(rise)
            z = u / rise
            fx = band(len(u), 900, 7900) * (0.012 * (1 - z) ** 2 + 0.002) * np.minimum(1, u * 8)
            fx += (
                0.003
                * np.sin(np.cumsum(2 * np.pi * (870 + 430 * z + 2.5 * np.sin(u * 44)) / sr))
                * np.sin(np.pi * z)
            )
            add(t, fx, p)
            boom(t + 0.012, 0.085, p)
        else:
            v = {1: 0.305, 2: 0.17, 3: 0.085, 4: 0.047}[int(k)]
            boom(t + 0.047, v, p)
            for _ in range({1: 240, 2: 65, 3: 35, 4: 22}[int(k)]):
                age = r.uniform(0.14, 4.56 if k == 1 else 1.66)
                crack(
                    t + age,
                    r.uniform(0.008, 0.043) * (1 if k == 1 else 0.65),
                    np.clip(p + r.uniform(-0.6, 0.6), -0.97, 0.97),
                )
    for i, (t, n, j) in enumerate(keytimes[1:]):
        if t - keytimes[i][0] < 0.022:
            continue
        u = times(0.026)
        z = (
            band(len(u), 2200, 5600) * 0.39
            + np.sin(2 * np.pi * r.uniform(900, 1560) * u) * 0.42
        ) * np.exp(-215 * u)
        z += band(len(u), 310, 820) * 0.58 * np.exp(-165 * u)
        add(t, z * (0.056 if j == 0 else r.uniform(0.008, 0.022)), r.uniform(-0.36, 0.36))
    out *= np.clip((len(out) - np.arange(len(out))) / sr / 0.34, 0, 1)[:, None]
    write(destination, sr, (np.tanh(out * 1.19) * 32100).astype("int16"))
