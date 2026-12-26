"""Original 'mass hero' style bed (no samples): tension build -> silence -> hero drop.
Heavy tom/thavil-style drums, brass power stabs, low choir-ish pad, ticking build.
Usage: python3 -I tools/mass_bed.py OUT.wav TOTAL_S DROP_S [bpm=150]"""
import sys, wave, numpy as np
SR = 48000; rng = np.random.default_rng(7)
out, T, D = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); bpm = float(sys.argv[4]) if len(sys.argv) > 4 else 150
b = 60 / bpm; n = int(T * SR); y = np.zeros((n, 2)); t = np.arange(n) / SR
def add(s, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if i >= n: return
    j = min(n, i + len(s)); s = s[: j - i] * g; y[i:j, 0] += s * (1 - max(pan, 0)); y[i:j, 1] += s * (1 + min(pan, 0))
def k_(L): return np.arange(int(L * SR)) / SR
def tom(f0=70, L=0.6, dec=6):
    k = k_(L); f = f0 * (1 + 1.5 * np.exp(-k * 30)); body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * dec)
    return np.tanh(2.2 * (body + rng.normal(size=len(k)) * 0.25 * np.exp(-k * 60)))
def slap(L=0.18):   # thavil-like rim/skin slap
    k = k_(L); return (rng.normal(size=len(k)) * 0.6 + np.sin(2 * np.pi * 380 * k)) * np.exp(-k * 35)
def brass(freqs, L, att=0.02, dec=1.8):
    k = k_(L); s = np.zeros(len(k))
    for f in freqs:
        for det in (-0.006, 0, 0.006):
            ph = (f * (1 + det) * k) % 1; s += (2 * ph - 1)              # saw stack
    s /= len(freqs) * 3; s = np.convolve(s, np.ones(9) / 9, "same")
    return np.tanh(2 * s) * np.minimum(1, k / att) * np.exp(-k / dec)
pre = D - 0.4
# build: low pad + ticking 16ths getting louder + rising toms
pad = sum(np.sin(2 * np.pi * f * t) for f in (55, 82.4, 110)) * (t < pre) * (0.2 + 0.8 * t / pre) / 3
y[:, 0] += pad * 0.25; y[:, 1] += pad * 0.25
x = 0.0
while x < pre:
    add(slap(0.06), x, 0.08 + 0.25 * x / pre, pan=0.4 if int(x / (b / 4)) % 2 else -0.4); x += b / 4
for i, x in enumerate(np.arange(0, pre, b)):
    if i % 4 == 0: add(tom(55, 0.9, 4), x, 0.5 + 0.4 * x / pre)
for x in np.arange(pre - 2 * b, pre, b / 4): add(tom(90 + 40 * (x - pre + 2 * b), 0.25, 12), x, 0.35)   # roll into the gap
# drop: hero groove — tom on 1 & 3, slaps syncopated, brass stabs every bar
bar = 4 * b; chords = [(73.4, 110, 146.8), (65.4, 98, 130.8), (58.3, 87.3, 116.5), (65.4, 98, 130.8)]
add(brass((36.7, 73.4, 110, 146.8), 2.5, 0.005, 1.2), D, 0.9)
add(tom(45, 1.4, 2.5), D, 1.0)
for i, x in enumerate(np.arange(D, T - 0.3, b / 2)):
    q = i % 8
    if q in (0, 4): add(tom(55, 0.7, 5), x, 0.95)
    if q in (3, 6, 7): add(tom(95, 0.3, 10), x, 0.45, pan=0.2)
    if q in (2, 5): add(slap(), x, 0.45, pan=-0.25)
    add(slap(0.05), x + b / 4, 0.12, pan=0.35)
for j, x in enumerate(np.arange(D + bar, T - 0.5, bar)):
    c = chords[j % 4]; add(brass(c, b * 1.5, 0.008, 0.6), x, 0.55); add(brass(c, b * 0.7, 0.008, 0.3), x + b * 2.5, 0.4)
y *= np.clip((T - t) / 1.4, 0, 1)[:, None]; y /= np.max(np.abs(y)) / 0.9
w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes()); w.close()
