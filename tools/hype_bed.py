"""Original build-up + drop bed for transformation reels (no samples).
Usage: python3 -I tools/hype_bed.py OUT.wav TOTAL_S DROP_S [bpm=120]
Riser (noise sweep, accelerating hats, tension drone) up to DROP_S, a 0.35 s gap, then kick/clap/sub/arp drop, 1.5 s tail fade."""
import sys, wave, numpy as np
SR = 48000
out, T, D = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); bpm = float(sys.argv[4]) if len(sys.argv) > 4 else 120
beat = 60 / bpm; n = int(T * SR); y = np.zeros((n, 2)); rng = np.random.default_rng(3)
t = np.arange(n) / SR
def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); j = min(n, i + len(sig)); s = sig[: j - i] * gain
    y[i:j, 0] += s * (1 - max(pan, 0)); y[i:j, 1] += s * (1 + min(pan, 0))
def env(L, a=0.002, d=0.2):
    k = np.arange(int(L * SR)) / SR; return np.minimum(1, k / a) * np.exp(-k / d)
def kick():
    k = np.arange(int(0.45 * SR)) / SR; f = 45 + 110 * np.exp(-k * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 7)
def clap():
    L = 0.22; return rng.normal(size=int(L * SR)) * env(L, 0.001, 0.05)
def hat(L=0.05):
    s = rng.normal(size=int(L * SR)); s = np.diff(np.r_[0, s]); return s * env(L, 0.0005, 0.015)
# --- build-up (0 .. D) ---
pre = D - 0.35
m = t < pre
sweep = rng.normal(size=n) * (t / pre) ** 2 * m
sweep = np.convolve(sweep, np.ones(6) / 6, "same")                  # soft noise swell
y[:, 0] += sweep * 0.10; y[:, 1] += sweep * 0.10
drone = (np.sin(2 * np.pi * 73.4 * t) + 0.5 * np.sin(2 * np.pi * 110 * t * (1 + 0.15 * t / pre))) * m * (0.3 + 0.7 * t / pre)
y[:, 0] += drone * 0.07; y[:, 1] += drone * 0.07
x = 0.0; step = beat                                                 # hats accelerate into the drop
while x < pre:
    add(hat(), x, 0.25 + 0.35 * x / pre, pan=0.3 if int(x / beat) % 2 else -0.3)
    step = max(beat / 4, beat * (1 - x / pre)); x += step
for b in np.arange(0, pre, beat * 2): add(kick(), b, 0.35 + 0.3 * b / pre)
# --- drop (D .. T) ---
notes = [146.8, 174.6, 220.0, 261.6, 220.0, 174.6, 196.0, 233.1]     # D minor arp
k = 0
for b in np.arange(D, T - 0.2, beat / 2):
    q = int(round((b - D) / (beat / 2)))
    if q % 2 == 0: add(kick(), b, 0.9)
    if q % 4 == 2: add(clap(), b, 0.35)
    add(hat(0.04), b + beat / 4, 0.22, pan=0.25)
    L = beat / 2; kk = np.arange(int(L * SR)) / SR; f = notes[k % len(notes)]; k += 1
    tone = (np.sign(np.sin(2 * np.pi * f * kk)) * 0.3 + np.sin(2 * np.pi * f * kk)) * np.exp(-kk * 6)
    add(tone, b, 0.10, pan=-0.2 if k % 2 else 0.2)
    if q % 2 == 0:
        sub = np.sin(2 * np.pi * 36.7 * kk) * np.minimum(1, kk / 0.01) * np.exp(-kk * 2.5); add(sub, b, 0.35)
imp = rng.normal(size=int(1.2 * SR)) * env(1.2, 0.001, 0.35); add(imp, D, 0.25)   # crash on the drop
fade = np.clip((T - t) / 1.5, 0, 1); y *= fade[:, None]
y /= np.max(np.abs(y)) / 0.9
w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((y * 32767).astype("<i2").tobytes()); w.close()
